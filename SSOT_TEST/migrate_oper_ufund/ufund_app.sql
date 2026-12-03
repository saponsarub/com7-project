-- Operation.Ufund_App · ใบสมัคร UFUND (ITOS) 1 แถวต่อ 1 application_id
-- ต้นฉบับ: query ของทีม UFUND · แก้ 26 พ.ย. 2026 ให้ไม่เบิ้ล (เดิม 1,251,314 ใบ → 1,313,467 แถว · เบิ้ล 59,336 ใบ)
-- จุดที่แก้มีป้าย [แก้ n] · บรรทัดอื่นเหมือนเดิม
--   [แก้ 1] M_CUST_PHONE_NO   ลูกค้า 1 คนมีหลายเบอร์ (มือถือ P02 · ที่ทำงาน P03 · เบอร์เก่า ACTIVE=0) → เบิ้ล 28,604 ใบ
--   [แก้ 2] INTERFACE_QUOTATIONS  ใบเสนอราคาบางใบมีแถว is_active=1 สองแถว → เบิ้ล 5 ใบ
--   [แก้ 3] M_Model           MODEL_CODE 90 รหัสมี 2 แถวเหมือนกัน (master ซ้ำ) → เบิ้ล 31,025 ใบ
--   [แก้ 4] CM_M_COMPANY_BRANCH  สาขา 0000 มี 2 ภาษา (THA / EN) → กันไว้ (ตอนนี้ยังไม่มีใบไหนโดน)
--   [แก้ 6] COMP_BRANCH_CODE ในใบสมัครเก็บ BRANCH_ID ไม่ใช่รหัสสาขา → join สาขาด้วย BRANCH_ID (เดิมได้ชื่อสาขาผิด / ว่าง 747k ใบ)
--   [แก้ 5] reason ใช้ + ต่อข้อความ → ถ้าช่องใดเป็น NULL ทั้งค่าเป็น NULL → เปลี่ยนเป็น concat
-- ข้อสังเกต (ยังไม่แก้ · รอเจ้าของ query ยืนยัน): reject_reason ใช้ APPROVE_REASON_DESC น่าจะผิดคอลัมน์

with app_reject_date as (select a.application_id, max(a.create_date) as reject_date
						from [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[R_APPLICATION_TRACK] a
						where a.[status] = 'R'
						group by a.application_id)

, app_cancle_date as	(select a.application_id, max(a.create_date) as cancle_date
						from [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[R_APPLICATION_TRACK] a
						where a.[status] in ('C1', 'C2')
						group by a.application_id)

-- [แก้ 1] เบอร์มือถือ (P02) ที่ยังใช้อยู่ (active = 1) · เหลือเบอร์เดียว = เบอร์ที่อัปเดตล่าสุด
, mobile1 as			(select m.customer_id, m.number,
								row_number() over (partition by m.customer_id order by m.update_date desc, m.phone_no_id desc) as rn
						from [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[M_CUST_PHONE_NO] m
						where m.phone_no_type_id = 'P02' and m.active = 1)

-- [แก้ 2] ใบเสนอราคาที่ active · เหลือแถวเดียว = แถวที่อัปเดตล่าสุด
--         ใช้ group by + max(วันที่อัปเดต|product_series) แทน row_number: ตารางนี้ไม่มี index · row_number ต้อง sort ทั้งตาราง (เกิน 10 นาที) · group by ~1 นาที
, quotation1 as			(select q.quotation_id,
								nullif(substring(max(isnull(convert(char(23), q.update_date, 121), '1900-01-01 00:00:00.000') + isnull(q.product_series, '')), 24, 200), '') as product_series
						from [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[INTERFACE_QUOTATIONS] q
						where q.is_active = 1
						group by q.quotation_id)

-- [แก้ 3] รุ่นสินค้า · เหลือแถวเดียวต่อ model_code (เลือกตัวที่ active ก่อน แล้วอัปเดตล่าสุด)
, model1 as				(select md.model_code, md.name_tha, md.brand_code,
								row_number() over (partition by md.model_code order by md.active desc, md.update_date desc, md.model_id desc) as rn
						from [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[M_Model] md)



select  appin.application_id
		,appin.app_code as application_no
		,cast(appin.LOAN_PRODUCT_ID as nvarchar)+'-'+cast(appin.LOAN_TYPE_ID as nvarchar) as product_id
		,cast(appin.DOCUMENT_DATE as date) as application_date
		,appin.COMP_BRANCH_CODE as application_branch_id
		,COMPANY_BRANCH_NAME as application_branch_name

		,prefix.name_tha as applicant_prefix
		--,'xx' as applicant_prefix

		--,appin.FIRST_NAME as applicant_name
		,'xx' as applicant_name

		--,appin.LAST_NAME as applicant_surname
		,'xx' as applicant_surname

		--,cust.ID_CARD_NO as applicant_citizen_id
		,'xx' as applicant_citizen_id

		--,mobile.number as applicant_mobile_no
		,'xx' as applicant_mobile_no

		,'xxx' as applicant_address_regis

		,'xxx' as applicant_address_current

		,'xxx' as applicant_address_delivery

		--,(income.salary + income.overtime + income.other_income) as applicant_monthly_income
		--,(income.HOUSE_PAYMENT+income.CAR_PAYMENT+income.CREDIT_CARD_PAYMENT+income.OTHER_EXPENSE+income.NCB_DEBT) as applicant_monthly_expense
		,appin.scoring_total as credit_score

		,'xx' as guarantor_prefix
		,'xx' as guarantor_name
		,'xx' as guarantor_surname
		,'xx' as guarantor_citizen_id
		,'xx' as guarantor_address_regis
		,'xx' as guarantor_address_current
		,'xx' as guarantor_address_delivery

		,appin.[status] as application_status_id
		,appin.sub_status as application_sub_status_id

		,appstatus.name_tha as application_status_description

		,cast(appin.APPROVE_CREATEDATE as date) as approve_date
		,cast(app_reject_date.reject_date as date) as reject_date
		,cast(app_cancle_date.cancle_date as date) as cancle_date

		-- [แก้ 5] เดิม a + b → ถ้าช่องใดว่าง (NULL) ทั้งค่าหาย · concat ข้าม NULL ให้
		,nullif(ltrim(rtrim(concat(appin.APPROVE_REASON_DESC, ' ', appin.APPROVE_REMARK))), '') as approve_reason
		,nullif(ltrim(rtrim(concat(appin.ANALYST_REASON_DESC, ' ', appin.APPROVE_REASON_DESC))), '') as reject_reason
		,nullif(ltrim(rtrim(concat(appin.CANCEL_CODE, ' ', appin.CANCEL_REMARK))), '') as cancle_reason

		,product_id.product_series
		,modelname.name_tha as application_model
		,modelname.brand_code as application_model_brand

from [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[R_APPLICATION] as appin
left join [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[CM_M_COMPANY_BRANCH] as brn
on appin.COMP_BRANCH_CODE = cast(brn.BRANCH_ID as varchar(20))								-- [แก้ 6] เดิม = brn.COMPANY_BRANCH_CODE
and brn.LANGUAGE_TYPE = 'THA'														-- [แก้ 4] เอาชื่อสาขาภาษาไทยแถวเดียว

left join [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[HP_COMMON_MASTER] as prefix
on  appin.title = prefix.master_id and prefix.master_type_id = 'CustomerTitle'

left join [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[M_CUST_CUSTOMER] as cust
on appin.customer_id = cust.customer_id

left join mobile1 as mobile															-- [แก้ 1] เดิม join M_CUST_PHONE_NO ตรง ๆ
on appin.customer_id = mobile.customer_id and mobile.rn = 1

--left join [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[M_CUST_ADDRESS] as regisaddress
--on appin.customer_id = regisaddress.customer_id and regisaddress.address_type_id = 'AD02'

--left join [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[M_CUST_ADDRESS] as currentaddress
--on appin.customer_id = currentaddress.customer_id and currentaddress.address_type_id = 'AD01'

--left join [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[M_CUST_ADDRESS] as deliveryaddress
--on appin.customer_id = deliveryaddress.customer_id and deliveryaddress.address_type_id = 'AD04'

--left join [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[M_CUST_OCCUPATION] as income
--on appin.customer_id = income.customer_id

left join [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[HP_COMMON_MASTER] as appstatus
on appin.sub_status = appstatus.master_id and appstatus.MASTER_TYPE_ID = 'AppSubStatus'

left join app_reject_date
on appin.application_id = app_reject_date.application_id

left join app_cancle_date
on appin.application_id = app_cancle_date.application_id

left join quotation1 as product_id													-- [แก้ 2] เดิม join INTERFACE_QUOTATIONS ตรง ๆ
on appin.QUOTATION_ID = product_id.QUOTATION_ID

left join model1 as modelname														-- [แก้ 3] เดิม join M_Model ตรง ๆ
on product_id.product_series = modelname.model_code and modelname.rn = 1
