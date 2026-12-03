# -*- coding: utf-8 -*-
"""รายการตาราง Phase 1A ที่จะดึงเข้า RAW — แก้ที่ไฟล์นี้ที่เดียว

แต่ละตาราง (T) บอกว่า
  bu        ระบบต้นทาง → กลายเป็น schema ปลายทาง raw_<bu>
  name      ชื่อตารางปลายทาง (ใน raw_<bu>)
  src       ชื่อตารางต้นทาง (schema.table) · ITOS ใช้ชื่อเต็มผ่าน linked server
  profile   profile ใน scripts/db.py ที่ใช้อ่านต้นทาง (read-only)
  key       คีย์เรียงสำหรับ keyset paging (ต้อง unique) · None = ใช้ PK ที่ 01_discover หาได้
  where     เงื่อนไขกรองต้นทาง (alias ตารางต้นทาง = x) เช่น ITEC ขายตั้งแต่ 2023
  mode      full     = โหลดครั้งแรกทีละ 50k ต่อจากคีย์ล่าสุดได้ · คืนต่อไปใช้ incr ถ้ามี watermark
            snapshot = ตารางเล็ก/ไม่มีคอลัมน์เวลาอัปเดต → โหลดใหม่ทั้งตารางทุกคืน (stage แล้วสลับ)
  watermark คอลัมน์เวลาอัปเดตสำหรับโหลดเฉพาะส่วนที่เปลี่ยน (incr)
  cat       Customer · Link · Value · Master — ตรงกับสีในสไลด์
  wait      เหตุผลที่ยังห้ามโหลด (เช่น ถูก mask) → 03_load_raw ข้ามให้เอง
  drop      คอลัมน์ที่ไม่เอา (รูป · binary · รหัสผ่าน)
  page_key  ตัดหน้าเป็นกลุ่ม (TOP … WITH TIES) แทน PK ยาว เช่น บรรทัดบิล ITEC ตัดตามบิล (ID, Branch) → บิลไม่ขาดกลาง batch
  mode=append  ตารางที่มีแต่เพิ่มแถวใหม่ (คีย์เพิ่มขึ้นเรื่อยๆ) → คืนต่อไปอ่านต่อจากคีย์ล่าสุด

กฎ: อ่านต้นทางแบบ read-only · ระบุคอลัมน์ชัดเจนเสมอ (ไม่มี SELECT *) · ไม่เกิน 50,000 แถวต่อครั้ง
"""
from dataclasses import dataclass, field

BATCH = 50_000
ITEC_FROM = "2023-01-01"            # ITEC เอายอดขายตั้งแต่ปี 2023 (ข้อมูลเริ่ม 2007)
LINK_ITOS = "ILOAN_DATASOURCE.ILOAN_DATASOURCE"   # ITOS อ่านผ่าน linked server บนเครื่อง K2


@dataclass
class T:
    bu: str
    name: str
    src: str
    profile: str
    cat: str
    key: tuple | None = None
    where: str | None = None
    mode: str = "full"
    watermark: str | None = None
    database: str | None = None
    wait: str | None = None
    drop: tuple = ()
    page_key: tuple | None = None
    recon: tuple | None = None          # (คอลัมน์วันที่, คอลัมน์ยอดเงิน|None) → 04_validate เทียบรายวัน 7 วันล่าสุด
    note: str = ""
    linked: bool = field(init=False, default=False)

    def __post_init__(self):
        self.linked = self.src.count(".") >= 3          # server.db.schema.table

    @property
    def fq(self):
        return f"raw_{self.bu}.{self.name}"


_sell_2023 = f"x.DocDate >= '{ITEC_FROM}'"
_line_2023 = ("EXISTS (SELECT 1 FROM dbo.Sell s WITH (NOLOCK) "
              f"WHERE s.ID = x.{{id}} AND s.Branch = x.{{br}} AND s.DocDate >= '{ITEC_FROM}')")

TABLES = [
    # ── ITEC-Rep · SSSynced50 ────────────────────────────────────────────
    T("itec", "Customer2", "dbo.Customer2", "itec", "Customer", watermark="UTime",
      wait="Customer2 ถูก mask อีกครั้งตั้งแต่ 16 พ.ย. — รอสิทธิ์ UNMASK"),
    T("itec", "Cus2Address", "dbo.Cus2Address", "itec", "Customer", watermark="UTime",
      wait="ถูก mask พร้อม Customer2 — รอสิทธิ์ UNMASK"),
    T("itec", "Cus2Sell", "dbo.Cus2Sell", "itec", "Link", watermark="UTime",
      where=_line_2023.format(id="SellID", br="SellBranch")),
    T("itec", "Sell", "dbo.Sell", "itec", "Value", watermark="UTime", where=_sell_2023, recon=("DocDate", "TotalPrice")),
    T("itec", "SellItem", "dbo.SellItem", "itec", "Value", watermark="UTime",
      where=_line_2023.format(id="ID", br="Branch"), page_key=("ID", "Branch"),
      note="จำนวน Number · มูลค่า PAV · serial · promo ต่อบรรทัด"),
    T("itec", "CNCus", "dbo.CNCus", "itec", "Value", watermark="UTime", where=_sell_2023, recon=("DocDate", "TotalPrice"),
      note="ใบลดหนี้ (คืนสินค้า)"),
    T("itec", "CNCusItem", "dbo.CNCusItem", "itec", "Value", watermark="UTime", page_key=("ID", "Branch"),
      where=f"EXISTS (SELECT 1 FROM dbo.CNCus c WITH (NOLOCK) WHERE c.ID = x.ID AND c.Branch = x.Branch AND c.DocDate >= '{ITEC_FROM}')",
      note="ReturnNumber · PAV ต่อบรรทัดที่ขาย → จำนวน/มูลค่าสุทธิ"),
    T("itec", "Customer", "dbo.Customer", "itec", "Master", mode="snapshot", note="รหัสบัญชี/ช่องทาง (GNR · UFUND · marketplace · dealer)"),
    T("itec", "CusType", "dbo.CusType", "itec", "Master", mode="snapshot"),
    T("itec", "CusGroup", "dbo.CusGroup", "itec", "Master", mode="snapshot"),
    T("itec", "Product", "dbo.Product", "itec", "Master", mode="snapshot"),
    T("itec", "Category", "dbo.Category", "itec", "Master", mode="snapshot"),
    T("itec", "Branch", "dbo.Branch", "itec", "Master", mode="snapshot"),
    T("itec", "Zone", "dbo.Zone", "itec", "Master", mode="snapshot"),
    T("itec", "Company", "dbo.Company", "itec", "Master", mode="snapshot"),

    # ── CRM · Aurora MySQL (crm_pool_prod) · VPN ─────────────────────────
    T("crm", "customer_master", "customer_master", "crm", "Customer", key=("id",), watermark="updated_at", database="crm_pool_prod"),
    T("crm", "members", "members", "crm", "Customer", key=("id",), watermark="updated_at", database="crm_pool_prod"),
    T("crm", "member_auth", "member_auth", "crm", "Customer", key=("id",), watermark="created_at", database="crm_pool_prod"),
    T("crm", "customers_order_ingestion", "customers_order_ingestion", "crm", "Value", key=("id",), mode="append", database="crm_pool_prod",
      recon=("order_date", "total_with_discount"),
      note="หัว order: สมาชิก · ช่องทาง · ยอด · sell_id / inv_ref → บิล ITEC"),

    # ── K2 · HPCOM7 (ไม่มีคอลัมน์อัปเดตที่เชื่อได้ → snapshot) ─────────────
    T("k2", "PERSON", "dbo.PERSON", "k2", "Customer", mode="snapshot"),
    T("k2", "ADDRESS", "dbo.ADDRESS", "k2", "Customer", mode="snapshot"),
    T("k2", "APPLICATION", "dbo.APPLICATION", "k2", "Link", mode="snapshot"),
    T("k2", "CONTRACT", "dbo.CONTRACT", "k2", "Value", mode="snapshot", recon=("MAKE_DATE", None)),
    T("k2", "PRODUCT", "dbo.PRODUCT", "k2", "Value", mode="snapshot", recon=("CREATE_DATE", "HP_AMT"), note="ราคา · เงินดาวน์ · ยอดจัด HP_AMT"),
    T("k2", "COLLECTION_OD_LATEST", "dbo.COLLECTION_OD", "k2", "Value", mode="snapshot", key=("CONTRACT_ID",),
      where="x.EXTRACT_DATE = (SELECT MAX(EXTRACT_DATE) FROM dbo.COLLECTION_OD WITH (NOLOCK))",
      note="เฉพาะวันล่าสุด = ยอดค้างตอนนี้ · ประวัติทั้งหมดอยู่ Phase 1B"),
    T("k2", "MT_STATUS", "dbo.MT_STATUS", "k2", "Master", mode="snapshot"),
    T("k2", "MT_BRAND", "dbo.MT_BRAND", "k2", "Master", mode="snapshot"),
    T("k2", "MT_SERIES", "dbo.MT_SERIES", "k2", "Master", mode="snapshot"),
    T("k2", "MT_CATEGORY", "dbo.MT_CATEGORY", "k2", "Master", mode="snapshot"),
    T("k2", "SETUP_PARTNER", "dbo.SETUP_PARTNER", "k2", "Master", mode="snapshot"),
    T("k2", "SETUP_PARTNER_BRANCH", "dbo.SETUP_PARTNER_BRANCH", "k2", "Master", mode="snapshot"),

    # ── ITOS · ILOAN_DATASOURCE ผ่าน linked server (ห้าม NOLOCK) ──────────
    #   linked server ไม่ส่ง PK/จำนวนแถวมา → ระบุ key เอง · 04_validate เช็กว่าไม่ซ้ำ
    T("itos", "M_CUST_CUSTOMER", f"{LINK_ITOS}.dbo.M_CUST_CUSTOMER", "k2", "Customer", mode="snapshot", key=("CUSTOMER_ID",)),
    T("itos", "M_CUST_PHONE_NO", f"{LINK_ITOS}.dbo.M_CUST_PHONE_NO", "k2", "Customer", mode="snapshot", key=("PHONE_NO_ID",)),
    T("itos", "M_CUST_ADDRESS", f"{LINK_ITOS}.dbo.M_CUST_ADDRESS", "k2", "Customer", mode="snapshot", key=("ADDRESS_ID",)),
    T("itos", "S_CONTRACT", f"{LINK_ITOS}.ext_collection.S_CONTRACT", "k2", "Value", mode="snapshot", key=("CONTRACT_ID",), recon=("CONTRACT_DATE", None)),
    T("itos", "S_ASSET", f"{LINK_ITOS}.ext_collection.S_ASSET", "k2", "Value", mode="snapshot", key=("ASSET_ID",)),
    T("itos", "S_OUTSTANDING", f"{LINK_ITOS}.ext_collection.S_OUTSTANDING", "k2", "Value", mode="snapshot", key=("OUTS_ID",)),

    # ── D365 F&O · syndpdev001 · Double7 (dou7) + Adept (bnn) ────────────
    T("d365", "tm_Customer", "dbo.tm_Customer", "fo_raw", "Customer", mode="snapshot",
      where="x.SysCompanyId IN ('dou7','bnn')", note="ชื่อ/TaxId ถูก mask — ชื่อจริงมาจาก invoice"),
    T("d365", "tb_SalesInvoice", "dbo.tb_SalesInvoice", "fo_raw", "Value", watermark="SysCreatedDateTime", recon=("InvoiceDate", "LineAmount"),
      where="x.SysCompanyId IN ('dou7','bnn')"),
    T("d365", "tm_Item", "dbo.tm_Item", "fo_raw", "Master", mode="snapshot", key=("SysCompanyId", "SysSourceRef", "RecId"),
      where="x.SysCompanyId IN ('dou7','bnn')", note="ReferenceId = รหัสสินค้า ITEC"),
    T("d365", "tm_Warehouse", "dbo.tm_Warehouse", "fo_raw", "Master", mode="snapshot"),
    T("d365", "tm_FinDimValueSet", "dbo.tm_FinDimValueSet", "fo_raw", "Master", mode="snapshot"),
]

BUS = ["itec", "crm", "k2", "itos", "d365"]


def pick(bu=None, table=None):
    """เลือกตารางตาม --bu / --table"""
    out = [t for t in TABLES if (not bu or t.bu == bu) and (not table or t.name.lower() == table.lower())]
    if not out:
        raise SystemExit(f"ไม่พบตาราง bu={bu} table={table}")
    return out
