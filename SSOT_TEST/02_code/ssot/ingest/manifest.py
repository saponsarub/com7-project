# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════════════════════════╗
║  manifest.py — ไฟล์ตั้งค่าหลักของ ingest: "ดึงตารางไหน · ดึงยังไง · ทีละเท่าไหร่"          ║
╚══════════════════════════════════════════════════════════════════════════════════════╝

ตั้งค่าอะไร ที่ไหน (สรุปทั้งระบบ)
────────────────────────────────────────────────────────────────────────────────────────
  อยากเปลี่ยน                          ไปแก้ที่
  ─────────────────────────────────    ─────────────────────────────────────────────────
  เพิ่ม/ลด ตารางที่ดึง                   ไฟล์นี้ → TABLES (ด้านล่าง)
  แถวต่อ 1 ครั้ง (batch)                 ไฟล์นี้ → BATCH
  incr ย้อนอ่านกี่วัน                     ไฟล์นี้ → OVERLAP_DAYS
  ITEC เอาข้อมูลตั้งแต่ปีไหน              ไฟล์นี้ → ITEC_FROM
  ดึงคืนละไม่เกินกี่ batch / ตาราง        register_task.ps1 -MaxBatches 200    (หรือ run_phase1a.py --max-batches)
  ดึงเฉพาะระบบไหน (crm · k2 …)           register_task.ps1 -Bu crm            (หรือ run_phase1a.py --bu crm)
  เวลาเริ่มทุกวัน                         register_task.ps1 -At 00:00
  รันนานสุดกี่ชั่วโมงแล้วตัด                register_task.ps1 -MaxHours 8
  ที่อยู่ฐาน (server · ชื่อฐาน)            02_code/db.py → PROFILES  (หรือ env เช่น CRM_SERVER)
  user / รหัสผ่าน                       env ระดับ User: CRM_USER · CRM_PWD · SSOT_TEST_USER · SSOT_TEST_PWD
  Python ตัวไหน                         env SSOT_PYTHON

แต่ละตาราง = T(...) 1 บรรทัด มีช่องดังนี้
  bu        ระบบต้นทาง → schema ปลายทางชื่อ raw_<bu>   (itec · crm · k2 · itos · d365)
  name      ชื่อตารางปลายทาง (ใน raw_<bu>)
  src       ชื่อตารางต้นทาง (schema.table) · ITOS ใช้ชื่อเต็มผ่าน linked server
  profile   ชื่อการเชื่อมต่อใน db.py ที่ใช้อ่านต้นทาง (อ่านอย่างเดียว)
  cat       กลุ่มข้อมูล Customer · Link · Value · Master (ตรงกับสีในสไลด์)
  key       คอลัมน์ที่ใช้เรียง/เดินหน้าทีละ batch (ต้องไม่ซ้ำ) · ไม่ใส่ = ใช้ PK ที่ 01_discover หาได้
  where     เงื่อนไขกรองต้นทาง (ตารางต้นทางมีชื่อเล่น x) เช่น "x.DocDate >= '2023-01-01'"
  mode      full      (ค่าเริ่มต้น) ครั้งแรกโหลดทั้งตาราง → ครบแล้วคืนต่อไปเป็น incr เอง (ถ้ามี watermark)
            snapshot  ตารางเล็ก / ไม่มีคอลัมน์เวลาแก้ไข → โหลดใหม่ทั้งตารางทุกคืน
            append    ตารางที่มีแต่แถวใหม่ (id เพิ่มขึ้นเรื่อยๆ) → คืนต่อไปอ่านเฉพาะ id ที่ใหม่กว่า
  watermark คอลัมน์เวลาแก้ไข (updated_at · UTime) → ใช้ดึงเฉพาะแถวที่เปลี่ยน (incr)
  database  ชื่อฐานต้นทาง (ใช้กับ CRM)
  wait      ใส่เหตุผลไว้ = ยังห้ามโหลด → 03_load_raw ข้ามให้เอง
  drop      คอลัมน์ที่ไม่เอา (รูป · binary · รหัสผ่าน)
  page_key  เดินหน้าทีละกลุ่มแทน PK ยาว เช่น บรรทัดบิล ITEC ตัดตามบิล (ID, Branch) → บิลไม่ขาดกลาง batch
  recon     (คอลัมน์วันที่, คอลัมน์ยอดเงิน) → 04_validate เทียบจำนวนแถว/ยอดเงินรายวัน 7 วันล่าสุดกับต้นทาง
  note      หมายเหตุ

กฎ: อ่านต้นทางอย่างเดียว · ระบุชื่อคอลัมน์เสมอ (ไม่มี SELECT *) · ไม่เกิน BATCH แถวต่อครั้ง
"""
from dataclasses import dataclass, field

# ── ⚙ ค่าที่ปรับได้ ─────────────────────────────────────────────────────────────────────
BATCH = 50_000                       # แถวต่อ 1 ครั้งที่อ่าน/เขียน (batch) · มากขึ้น = รอบน้อยลงแต่กินหน่วยความจำ/ล็อกนานขึ้น
OVERLAP_DAYS = 1                     # โหมด incr อ่านย้อนจาก watermark ล่าสุดกี่วัน (กันแถวตกหล่นช่วงรอยต่อ)
ITEC_FROM = "2023-01-01"            # ITEC เอายอดขายตั้งแต่ปี 2023 (ข้อมูลเริ่ม 2007)
LINK_ITOS = "ILOAN_DATASOURCE.ILOAN_DATASOURCE"   # ITOS อ่านผ่าน linked server บนเครื่อง K2


@dataclass
class T:
    """นิยามตาราง 1 ตาราง (ความหมายของแต่ละช่องอยู่ด้านบนไฟล์)"""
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
        # ชื่อมี 4 ส่วน (server.db.schema.table) = อ่านผ่าน linked server → ห้ามใส่ NOLOCK
        self.linked = self.src.count(".") >= 3          # server.db.schema.table

    @property
    def fq(self):
        """ชื่อเต็มปลายทาง เช่น raw_crm.members (ใช้ใน log)"""
        return f"raw_{self.bu}.{self.name}"


# เงื่อนไขกรอง ITEC: หัวบิลตั้งแต่ ITEC_FROM / บรรทัดบิลที่หัวบิลอยู่ในช่วงนั้น
_sell_2023 = f"x.DocDate >= '{ITEC_FROM}'"
_line_2023 = ("EXISTS (SELECT 1 FROM dbo.Sell s WITH (NOLOCK) "
              f"WHERE s.ID = x.{{id}} AND s.Branch = x.{{br}} AND s.DocDate >= '{ITEC_FROM}')")

# ── 📋 ตารางที่จะดึง (เพิ่ม/ลด/แก้ ที่นี่) ─────────────────────────────────────────────────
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

    # ── CRM · Aurora MySQL (crm_pool_prod) · ต่อจาก IP ออฟฟิศ ไม่ต้อง VPN ─────
    #   customer_master / members → full ครั้งแรก แล้ว incr ตาม updated_at
    #   member_auth               → incr ตาม created_at (เห็นแค่แถวใหม่ — ไม่มี updated_at)
    #   customers_order_ingestion → append ตาม id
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

    # ── EV GI = GI Core · MySQL aion (DigitalOcean) · ระบบขาย Aion + แท็กซี่ EV7 ของกลุ่ม GI ──────
    #   ทั้งฐานเล็ก (~1.2M แถว) → snapshot ทุกคืน (เห็นแถวที่ถูกลบด้วย) · เวลาในฐานเป็น UTC
    #   ไม่เอา: EV7 Taxi DB / GPS (โปรเจกต์แท็กซี่แยก ไม่ใช่ SSOT) · ตาราง user (พนักงาน · มีรหัสผ่าน)
    #   drop = คอลัมน์ที่เก็บ path ไฟล์รูป/เอกสาร (บัตรประชาชน · สลิป · เอกสารไฟแนนซ์)
    T("gicore", "customers", "customers", "evgi", "Customer", key=("id_customer",), mode="snapshot", database="aion",
      note="ลูกค้า · tel ใช้ได้ 98% · IdentityCard ผ่าน checksum 27% · ห้ามใช้ email จับคู่ · fisrt_name สะกดผิดในต้นทาง"),
    T("gicore", "taxi", "taxi", "evgi", "Customer", key=("id_taxi",), mode="snapshot", database="aion",
      drop=("cancel_slip", "contact_docs"),
      note="ใบสมัครแท็กซี่ · 72% ไม่มี id_cus_2 → ชื่อ/เบอร์อยู่ใน customer_name / new_tel · id_taxi = EV7 id_taxi"),
    T("gicore", "booking", "booking", "evgi", "Value", key=("id_booking",), mode="snapshot", database="aion",
      drop=("IdentityCard_Image", "Summary_Last_Docs", "Summary_Last_Docs_2", "Summary_Last_Docs_3", "Summary_Last_Docs_4",
            "finance_docs", "receive_voucher"),
      recon=("createdAt", "deposit"), note="การจองรถ · deposit · order_type normal/fleet · is_cancel เป็นข้อความ"),
    T("gicore", "booking_contract", "booking_contract", "evgi", "Value", key=("id_contract",), mode="snapshot", database="aion",
      note="สัญญา cash/leasing · ราคา · ดาวน์ · งวด"),
    T("gicore", "cars_series", "cars_series", "evgi", "Master", key=("id_serie",), mode="snapshot", database="aion", drop=("image",)),
    T("gicore", "cars_colors", "cars_colors", "evgi", "Master", key=("id_color",), mode="snapshot", database="aion", drop=("image", "image_in")),
    T("gicore", "locations", "locations", "evgi", "Master", key=("location_id",), mode="snapshot", database="aion", note="สาขา/โชว์รูม"),
    T("gicore", "company", "company", "evgi", "Master", key=("company_id",), mode="snapshot", database="aion", drop=("qr_payment",)),
    T("gicore", "provinces", "provinces", "evgi", "Master", key=("id_province",), mode="snapshot", database="aion"),
    T("gicore", "amphures", "amphures", "evgi", "Master", key=("id_amphure",), mode="snapshot", database="aion"),
    T("gicore", "districts", "districts", "evgi", "Master", key=("id_district",), mode="snapshot", database="aion",
      note="customers.id_district_2 → districts → amphures → provinces"),
]

BUS = ["itec", "crm", "k2", "itos", "d365", "gicore"]


def pick(bu=None, table=None):
    """เลือกตารางจาก TABLES ตาม --bu / --table ที่ส่งมาทาง command line

    pick("crm")             → 4 ตารางของ CRM
    pick("crm", "members")  → เฉพาะ members
    pick()                  → ทุกตาราง
    ไม่เจอเลย → หยุดโปรแกรมพร้อมข้อความ (กันพิมพ์ชื่อผิดแล้วนึกว่าโหลดแล้ว)
    """
    out = [t for t in TABLES if (not bu or t.bu == bu) and (not table or t.name.lower() == table.lower())]
    if not out:
        raise SystemExit(f"ไม่พบตาราง bu={bu} table={table}")
    return out
