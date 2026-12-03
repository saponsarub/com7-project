# Rule base — EV business (from the team's Obsidian vault, checked against data Nov 2026)

## Organisation
- GI (Gold Integrate) = GAC Aion dealer in the COM7 group · companies GI (HQ) + GI01–GI12 (Bang Khae, Min Buri, Ram Inthra, Silom, Ubon, Mahachai, Salaya, Vibhavadi, Phibun Songkhram, Ayutthaya, Chiang Mai).
- EV7 = electric-taxi programme (Grab / LINE MAN): applicants lease-purchase through GI Core; after delivery the car moves to the EV7 Taxi DB (contracts, instalments, GPS, remote charge cut-off). Policy "4OD": 4 days overdue → charging cut remotely.
- GI Core = the main sales system (MySQL aion): customer → interest (lead) → test drive → booking → contract → delivery; and taxi application → approval → contract → delivery. Other systems: D365 (old GI), AION DMS, EV7CORE, EV7 Tracking, RPA between them.

## Definitions (use exactly)
- ใบจอง / bookings = booking_daily.n by booking date, incl. later cancelled · net = n − cancelled · cancel rate = cancelled / n (current status; recent months can still rise).
- fleet = order_type 'fleet' (~1% of bookings, B2B).
- สัญญา / contracts / ยอดขาย = contract_monthly.n by contract month (not booking month) · leasing vs cash = mode.
- Finance company (ไฟแนนซ์) = contract_monthly.finance (normalized: กรุงศรี ออโต้ · ทิสโก้ · ทีทีบี (ทหารไทยธนชาต) · นิสสัน ลีสซิ่ง · ลีสซิ่งกสิกรไทย · ลีสซิ่งไอซีบีซี · ไทยพาณิชย์). Raw finance_company changed naming in May 2026 — never compare years on it.
- Average car price = sum_price / n_priced (never / n) · average instalments = sum_months / n for leasing.
- Taxi applications = taxi_daily.n by application date · delivered = status 'delivery' (current status of those applications, not a delivery date) · approved or later = pre_approve, Approve, wait_match_car, wait_contract, check_slip_delivery, delivery.
- Leads = interest_daily.n · test drives = testdrive_daily.n with cancelled = 0 · stock for sale = stock_now status_car 'Available' (as of sync date only) · new customers = customers_monthly.n (province known for only ~1/3).
- Funnel interest → test drive → booking → contract counts each step in the same period; it is not a cohort — say so.

## Statuses
- booking.status_match (new bookings ~2026; older = '(ไม่ระบุ)'): a_wait_match → b_wait_approve → c_wait_create_c → d_create_c → f_wait_check_c → g_wait_approve_c → h_approve_c → h2_wait_gi / h3_gi_reject / h4_gi_pass → h5_sa_pass → h6_wait_delivery · exits: e_reject, i_reject_c, j_cancel_c, gg_gm_cancel.
- taxi.status: Wait (contact / documents — most) → pre_approve → Approve → wait_match_car → wait_contract → check_slip_delivery → delivery · exits: Reject, Not_interest; Rework = sent back to fix documents.
- taxi.assessment = lead temperature by sales: HOT · WARM · COOL · LOST · taxi.is_taxi = 1 probably "already a taxi driver" [inferred].

## Data caveats
- Times converted to Thai time. Data starts: customers 2024-03 · bookings 2024-05 · taxi 2025-03. The current month is partial — say so in month-on-month comparisons.
- Branch → company is mapped for only some branches ('-' = not mapped) → company totals are incomplete.
- Booking cancellations are rarely recorded recently → a 0% cancel rate is a data gap, not proof of no cancellations.
- Customer e-mail is unusable as identity; mobile is valid for 98%; national ID passes checksum for 27%. 72% of taxi applicants are not linked to customers.
- PDI / delivery-check modules and MIS document numbers are unused (empty).

## Privacy
- Only aggregates here: no names, phones, IDs, addresses, plates or VINs. Requests for individual people → not available here; ask the system owner with proper rights.
