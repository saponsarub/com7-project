-- ต้นฉบับ: query ของพี่ในทีม UFUND (ได้รับ 26 พ.ย. 2026) · เก็บไว้เทียบกับ ufund_app.sql (ฉบับแก้ไม่เบิ้ล)
-- query นี้ห่อด้วย group by ... having count(*) <> 1 เพื่อหาใบที่เบิ้ล → ได้ 59,336 ใบ (ใบสมัคร 1,251,314 ใบ → 1,313,467 แถว)
with app_reject_date as (select a.application_id, max(a.create_date) as reject_date
						from [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[R_APPLICATION_TRACK] a
						where a.[status] = 'R'
						group by a.application_id)

, app_cancle_date as	(select a.application_id, max(a.create_date) as cancle_date
						from [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[R_APPLICATION_TRACK] a
						where a.[status] in ('C1', 'C2')
						group by a.application_id)



select aa.application_id, count(*)
from
(select  appin.application_id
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

		,appin.APPROVE_REASON_DESC+APPROVE_REMARK as approve_reason
		,appin.ANALYST_REASON_DESC+appin.APPROVE_REASON_DESC as reject_reason
		,appin.CANCEL_CODE + appin.CANCEL_REMARK as cancle_reason

		,product_id.product_series
		,modelname.name_tha as application_model
		,modelname.brand_code as application_model_brand

from [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[R_APPLICATION] as appin
left join [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[CM_M_COMPANY_BRANCH] as brn
on appin.COMP_BRANCH_CODE = brn.COMPANY_BRANCH_CODE

left join [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[HP_COMMON_MASTER] as prefix
on  appin.title = prefix.master_id and prefix.master_type_id = 'CustomerTitle'

left join [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[M_CUST_CUSTOMER] as cust
on appin.customer_id = cust.customer_id

left join [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[M_CUST_PHONE_NO] as mobile
on appin.customer_id = mobile.customer_id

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

left join [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[INTERFACE_QUOTATIONS] as product_id
on appin.QUOTATION_ID = product_id.QUOTATION_ID and product_id.is_active = 1

left join [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[M_Model] as modelname
on product_id.product_series = modelname.model_code) aa
group by aa.application_id
having count(*) <> 1
