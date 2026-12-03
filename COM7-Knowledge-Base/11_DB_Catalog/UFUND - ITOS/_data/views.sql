-- dbo.V_Contract_DPD_List

CREATE   VIEW [dbo].[V_Contract_DPD_List]
AS
    SELECT
        EOMONTH(DATEFROMPARTS(h.AsOfYear, h.AsOfMonth, 1)) AS AsOfDate,
        h.CONT_CODE                                        AS CONTRACT_NO,
        h.DPD                                               AS DPD
    FROM [ext_cash_receive].[T_SnapShort_Report_OutStanding_Hp] h
    LEFT JOIN [dbo].[CASH_RECEIVE_T_CONTRACT] c
           ON c.Contract_Code = h.CONT_CODE
    -- Exclude cancelled contracts (TEM); contracts with no status / no match in CASH_RECEIVE_T_CONTRACT are kept.
    WHERE COALESCE(c.Contract_Status, '') <> 'TEM';


-- sys.database_firewall_rules
CREATE VIEW sys.database_firewall_rules AS SELECT id, name, start_ip_address, end_ip_address, create_date, modify_date FROM sys.database_firewall_rules_table

-- dbo.V_EGG_ADDRESS
/*
  Generated from: D:\Work-Space-Com7\Work_ai\raw-sources\ufund-wiki-db\ufund-custom-table\..\docs\db-wiki\config\iloan-prd.env
  Generated at: 2026-06-30 16:02:44
  Source database: ILOAN_FRONTEND
  Target database: ILOAN_DATASOURCE
  Purpose: create external source/table dependencies and local EGG views in ILOAN_DATASOURCE
  Note: view bodies default to frontend V_EGG definitions, with selected overrides aligned to newer Sp_EGG logic.
*/


CREATE   VIEW [dbo].[V_EGG_ADDRESS]
AS
SELECT
    ADDRESS_ID = app.APPLICATION_ID,
    PERSON_ID = app.CUSTOMER_ID,
    CIF_PERSON_ID = NULL,
    JURISTIC_ID = NULL,
    QUOTATION_ID = app.QUOTATION_ID,
    A1_MASTER = NULL,
    A1_COPY = NULL,
    A1_NO = a1.HOUSE_NO,
    A1_MOI = a1.VILLAGE_NO,
    A1_VILLAGE = a1.VILLAGE_NAME,
    A1_BUILDING = a1.BUILDING,
    A1_FLOOR = a1.FLOOR,
    A1_ROOM_NO = a1.ROOM_NO,
    A1_SOI = a1.SOI,
    A1_ROAD = a1.ROAD,
    A1_PROVINCE = a1.PROVINCE_CODE,
    A1_DISTRICT = a1.DISTRICT_CODE,
    A1_SUBDISTRICT = a1.SUBDISTRICT_CODE,
    A1_POSTALCODE = a1.ZIPCODE_CODE,
    A1_OWNER_TYPE = a1.LIVING_STATUS_ID,
    A1_LIVEING_TIME = REPLACE(a1.LIVING_TIME, N'ปี', ''),
    A1_PHONE = a1.TEL,
    A1_LATITUDE = a1.LATITUDE,
    A1_LONGITUDE = a1.LONGITUDE,
    A2_MASTER = NULL,
    A2_COPY = NULL,
    A2_NO = a2.HOUSE_NO,
    A2_MOI = a2.VILLAGE_NO,
    A2_VILLAGE = a2.VILLAGE_NAME,
    A2_BUILDING = a2.BUILDING,
    A2_FLOOR = a2.FLOOR,
    A2_ROOM_NO = a2.ROOM_NO,
    A2_SOI = a2.SOI,
    A2_ROAD = a2.ROAD,
    A2_PROVINCE = a2.PROVINCE_CODE,
    A2_DISTRICT = a2.DISTRICT_CODE,
    A2_SUBDISTRICT = a2.SUBDISTRICT_CODE,
    A2_POSTALCODE = a2.ZIPCODE_CODE,
    A2_OWNER_TYPE = a2.LIVING_STATUS_ID,
    A2_LIVEING_TIME = REPLACE(a2.LIVING_TIME, N'ปี', ''),
    A2_PHONE = a2.TEL,
    A2_LATITUDE = a2.LATITUDE,
    A2_LONGITUDE = a2.LONGITUDE,
    A3_MASTER = NULL,
    A3_COPY = NULL,
    A3_NO = a3.HOUSE_NO,
    A3_MOI = a3.VILLAGE_NO,
    A3_VILLAGE = a3.VILLAGE_NAME,
    A3_BUILDING = a3.BUILDING,
    A3_FLOOR = a3.FLOOR,
    A3_ROOM_NO = a3.ROOM_NO,
    A3_SOI = a3.SOI,
    A3_ROAD = a3.ROAD,
    A3_PROVINCE = a3.PROVINCE_CODE,
    A3_DISTRICT = a3.DISTRICT_CODE,
    A3_SUBDISTRICT = a3.SUBDISTRICT_CODE,
    A3_POSTALCODE = a3.ZIPCODE_CODE,
    A3_OWNER_TYPE = a3.LIVING_STATUS_ID,
    A3_LIVEING_TIME = REPLACE(a3.LIVING_TIME, N'ปี', ''),
    A3_PHONE = a3.TEL,
    A3_LATITUDE = a3.LATITUDE,
    A3_LONGITUDE = a3.LONGITUDE,
    A4_MASTER = NULL,
    A4_COPY = NULL,
    A4_NO = NULL,
    A4_MOI = NULL,
    A4_VILLAGE = NULL,
    A4_BUILDING = NULL,
    A4_FLOOR = NULL,
    A4_ROOM_NO = NULL,
    A4_SOI = NULL,
    A4_ROAD = NULL,
    A4_PROVINCE = NULL,
    A4_DISTRICT = NULL,
    A4_SUBDISTRICT = NULL,
    A4_POSTALCODE = NULL,
    A4_OWNER_TYPE = NULL,
    A4_LIVEING_TIME = NULL,
    A4_PHONE = NULL,
    A4_LATITUDE = aw.LATITUDE,
    A4_LONGITUDE = aw.LONGITUDE,
    A_MASTER_WORK = NULL,
    A_COPY_WORK = NULL,
    A_NO_WORK = aw.HOUSE_NO,
    A_MOI_WORK = aw.VILLAGE_NO,
    A_VILLAGE_WORK = aw.VILLAGE_NAME,
    A_BUILDING_WORK = aw.BUILDING,
    A_FLOOR_WORK = aw.FLOOR,
    A_ROOM_NO_WORK = aw.ROOM_NO,
    A_SOI_WORK = aw.SOI,
    A_ROAD_WORK = aw.ROAD,
    A_PROVINCE_WORK = aw.PROVINCE_CODE,
    A_DISTRICT_WORK = aw.DISTRICT_CODE,
    A_SUBDISTRICT_WORK = aw.SUBDISTRICT_CODE,
    A_POSTALCODE_WORK = aw.ZIPCODE_CODE,
    A_OWNER_TYPE_WORK = NULL,
    A_LIVEING_TIME_WORK = REPLACE(aw.LIVING_TIME, N'ปี', ''),
    A_PHONE_WORK = aw.TEL,
    A_LATITUDE_WORK = NULL,
    A_LONGITUDE_WORK = NULL,
    A_NAME_WORK = NULL
FROM [dbo].[R_APPLICATION] app
LEFT JOIN [dbo].[M_CUST_ADDRESS] a1
    ON app.CUSTOMER_ID = a1.CUSTOMER_ID
   AND a1.ADDRESS_TYPE_ID = 'AD02'
LEFT JOIN [dbo].[M_CUST_ADDRESS] a2
    ON app.CUSTOMER_ID = a2.CUSTOMER_ID
   AND a2.ADDRESS_TYPE_ID = 'AD01'
LEFT JOIN [dbo].[M_CUST_ADDRESS] a3
    ON app.CUSTOMER_ID = a3.CUSTOMER_ID

-- dbo.V_EGG_APPLICATION

CREATE   VIEW [dbo].[V_EGG_APPLICATION]
AS
SELECT
    APP_ID = RA.APPLICATION_ID,
    PROJECT = RA.PROJECT_CODE,
    STATUS_ID = ISNULL(MS.STATUS_ID, '2'),
    APPLICATION_NUMBER = RA.APP_CODE,
    APP_DATE = RA.DOCUMENT_DATE,
    CUSTOMER_NAME = RA.FIRST_NAME + ' ' + RA.LAST_NAME,
    CIF_PERSON_ID = RA.CUSTOMER_ID,
    PERSON_ID = RA.CUSTOMER_ID,
    JURISTIC_ID = NULL,
    PARTNER_ID = NULL,
    P_BRANCH_TYPE = RA.COMP_CODE,
    P_BRANCH_ID = RA.COMP_BRANCH_CODE,
    PRODUCT_ID = AO.ASSET_ID,
    CHECKER_ID = RA.VERIFY_USERID,
    CHECKER_RESULT = RA.VERIFY_REASON_TYPE,
    APPROVE_ID = NULL,
    SCORING = NULL,
    EMP_ID = NULL,
    EMP_ID_Global = NULL,
    EMP_ComCode = RA.COMP_CODE,
    QUOTATION_ID = RA.QUOTATION_ID,
    CREATE_DATE = RA.CREATE_DATE,
    UPDATE_DATE = RA.UPDATE_DATE,
    NAME_MAKE = NULL,
    PROJECT_TYPE = NULL,
    MEMBER_REF = (
        SELECT pdp.MEMBER_REFCODE
        FROM [dbo].[R_APP_PERSONAL_DATA_PROTEC] pdp
        WHERE pdp.APP_ID = RA.APPLICATION_ID
          AND pdp.PERSONAL_DATA_TYPE = 'CONSENT_NCB'
          AND pdp.AGREE_FLAG = 1
    ),
    PROC_INST_ID = NULL,
    EMP_NAME = NULL
FROM [dbo].[R_APPLICATION] RA
LEFT JOIN [dbo].[M_CUST_CUSTOMER] MC
    ON RA.CUSTOMER_ID = MC.CUSTOMER_ID
LEFT JOIN [dbo].[M_ASSET_OTHER] AO
    ON RA.CUSTOMER_ID = AO.CUSTOMER_ID
LEFT JOIN [dbo].[HP_COMMON_M_STATUS_MAPPING] MS
    ON MS.ILOAN_APP_STATUS COLLATE Thai_CI_AS = RA.STATUS
   AND (
        MS.ILOAN_APP_SUBSTATUS COLLATE Thai_CI_AS = RA.SUB_STATUS
        OR MS.ILOAN_APP_SUBSTATUS IS NULL
        OR RA.SUB_STATUS IS NULL
   )


-- dbo.V_EGG_APPROVAL_HISTORY

CREATE   VIEW [dbo].[V_EGG_APPROVAL_HISTORY]
AS
SELECT [APPROVE_ID]
      ,[APPLICATION_ID]
      ,[APP_CODE]
      ,[CA_STATUS_CODE]
	  , APR.STATUS_NAME
      ,[ILOAN_STATUS]
      ,[ILOAN_STATUS_SUB]
      ,APP.[CREATE_BY]
      ,APP.[CREATE_DATE]
      ,[COMP_CODE]
      ,[COMP_BRANCH_CODE]
      ,[MEMO]
  FROM [dbo].[R_APP_APPROVEL] as APP
  LEFT JOIN [dbo].[HP_COMMON_CA_STATUS_APPROVE] AS APR
  ON APP.[CA_STATUS_CODE] = APR.STATUS_CODE


-- dbo.V_EGG_CONTRACT

CREATE   VIEW [dbo].[V_EGG_CONTRACT]
AS
SELECT
		CONTRACT_ID				 = RC.CONTRACT_ID,
		STATUS_ID				 = 9,
		STATUS_HP				 = null,
		APP_ID					 = RC.APPLICATION_ID,
		PERSON_ID				 = RC.CUSTOMER_ID,
		PARTNER_ID				 = NULL,
		P_BRANCH_ID				 = RC.COMP_BRANCH_CODE,
		EMP_ID					 = NULL,
		CIF_PERSON_ID			 = NULL,
		PRODUDCT_ID				 = MO.ASSET_ID,
		REPAY_ID				 = NULL,
		APPLICATION_NUMBER		 = RC.APP_CODE,
		CONTRACT_NUMBER			 = RC.CONT_CODE,
		CUSTOMER_NAME			 = RC.FIRST_NAME + ' ' + RC.LAST_NAME,
		MAKE_DATE				 = NULL,
		CONTRACT_START			 = RC.CONTRACT_DATE,
		CONTRACT_END			 = RC.MATURITY_DATE,
		PERIOD_DATE				 = RC.FIRST_PAYMENT_DATE,
		INSTALL_NUM_FINAL		 = HP.PERIOD_PAYMENT,
		OVERDUE					 = NULL,
		ASSIGN_DATE				 = NULL,
		COLLECTION_NAME			 = NULL,
		ROLE_COLLECTION			 = NULL,
		SERIAL_NUMBER			 = MO.SERIAL_NO,
		CREATE_DATE				 = RC.CREATE_DATE,
		UPDATE_DATE				 = RC.UPDATE_DATE,
		NAME_MAKE				 = NULL,
		PROJECT_TYPE			 = NULL,
		FLAG_SEND_S9			 = NULL,
		DATE_SEND_S9			 = NULL

		FROM [dbo].[R_CONTRACT] RC
		JOIN [dbo].[M_ASSET_OTHER] MO
		ON RC.CUSTOMER_ID = MO.CUSTOMER_ID
		LEFT JOIN [dbo].[R_APP_HP] as HP
		ON RC.APPLICATION_ID = HP.APPLICATION_ID
		--WHERE CONVERT(date,RC.CONTRACT_DATE) = @FromDate


-- dbo.V_EGG_CUSTOMER_CARD

CREATE   VIEW [dbo].[V_EGG_CUSTOMER_CARD]
AS
SELECT
		  ID							= CI.InsD_Id,
		  CONTRACT_ID					= CI.InsD_ContractId,
		  CONTRACT_NUMBER				= CI.InsD_ContractCode,
		  APPLICATION_NUMBER			= CON.APP_CODE,
		  INSTALL_NUM					= CI.InsD_Period,
		  DUEDATE						= CI.InsD_DueDate,
		  INSTALL_AMT					= CI.InsD_InstallmentTotal,
		  PAY_PRINCIPLE					= CI.InsD_Principal,
		  PAY_INTEREST					= CI.InsD_Interest,
		  PAY_INSTALL_VAT				= CI.InsD_Vat,
		  OUTSTD_SUM_PRINCIPLE			= CI.InsD_PrincipalBalance,
		  OUTSTD_SUM_INTEREST			= CI.InsD_InterestBalance,
		  DISCOUNT_AMT					= NULL,
		  INVOICE_NUMBER				= FORMAT(CI.InsD_DueDate,'yyyyMMdd')+'-'+FORMAT(CI.InsD_ContractId,'0'),
		  RECEIPT_NUMBER				= NULL,
		  SUM_OUTSTAND					= NULL,
		  INSTALL_OD_01					= NULL,
		  INSTALL_OD_02					= NULL,
		  INSTALL_OD_SUM				= NULL,
		  SUM_OD_AMT					= NULL,
		  PENALTY_AMT					= CI.InsD_PenaltyAmount,
		  COLLECT_AMT					= CI.InsD_InstallmentReceived,
		  REVENUE_INS_MARGIN			= NULL,
		  REVENUE_INS_MARGIN_OUTSTD		= NULL,
		  FEE_INSTALL					= CI.InsD_FeeBalance,
		  FEE_SUM						= CI.InsD_FeeAmount
		  FROM [dbo].[CASH_RECEIVE_INSTALLMENT_DETAIL] CI
		  INNER JOIN [dbo].[R_CONTRACT] AS CON
		  ON CI.InsD_ContractId = CON.CONTRACT_ID


-- dbo.V_EGG_MT_CATEGORY

CREATE   VIEW [dbo].[V_EGG_MT_CATEGORY]
AS
SELECT [CATEGORY_ID]
      ,[CATEGORY_CODE]
      ,[CATEGORY_NAME]
      ,[GROUP_CATE_ID]
      ,[BUNDLE_WARRANTY_STATUS]
      ,[ACTIVE_STATUS]
  FROM [dbo].[MT_CATEGORY]


-- dbo.V_EGG_MT_OCCUPATION

CREATE   VIEW [dbo].[V_EGG_MT_OCCUPATION]
AS
SELECT
		Ocpt_ID			= MO.Ocpt_ID,
        Ocpt_name		= MO.Ocpt_name,
        Flag_Ocpt		= MO.Flag_Ocpt,
        GROUP_INCOME	= MO.GROUP_INCOME,
        GROUP_TYPE		= MO.GROUP_TYPE,
        GROUP_RISK		= MO.GROUP_RISK,
        Ocpt_Active		= MO.Ocpt_Active
	FROM [dbo].[HP_COMMON_M_OCCUPATION] MO


-- dbo.V_EGG_MT_PAY_TYPE

CREATE   VIEW [dbo].[V_EGG_MT_PAY_TYPE]
AS
SELECT
		PAY_TYPE_ID		= MM.MASTER_ID,
        PAY_TYPE_NAME	= MM.NAME_THA

	FROM [dbo].[HP_COMMON_MASTER] MM
    WHERE MASTER_TYPE_ID = 'ReceiveChannelType'


-- dbo.V_EGG_PDPA

CREATE   VIEW [dbo].[V_EGG_PDPA]
AS
SELECT
    ID = RA.APPLICATION_ID,
    Project = RA.PROJECT_CODE,
    State = 'Quotation',
    TransactionID = RA.QUOTATION_ID,
    PDPAPersonal = (
        SELECT TOP (1) p.AGREE_FLAG
        FROM [dbo].[R_APP_PERSONAL_DATA_PROTEC] p
        WHERE p.PERSONAL_DATA_TYPE = 'PDPA_PERSONAL'
          AND p.APP_ID = RA.APPLICATION_ID
          AND p.ACTIVE = 1
    ),
    PDPADevelopment = (
        SELECT TOP (1) p.AGREE_FLAG
        FROM [dbo].[R_APP_PERSONAL_DATA_PROTEC] p
        WHERE p.PERSONAL_DATA_TYPE = 'PDPA_DEVELOPMENT'
          AND p.APP_ID = RA.APPLICATION_ID
          AND p.ACTIVE = 1
    ),
    PDPAPromotion = (
        SELECT TOP (1) p.AGREE_FLAG
        FROM [dbo].[R_APP_PERSONAL_DATA_PROTEC] p
        WHERE p.PERSONAL_DATA_TYPE = 'PDPA_PROMOTION'
          AND p.APP_ID = RA.APPLICATION_ID
          AND p.ACTIVE = 1
    ),
    PDPASendEGG = (
        SELECT TOP (1) p.AGREE_FLAG
        FROM [dbo].[R_APP_PERSONAL_DATA_PROTEC] p
        WHERE p.PERSONAL_DATA_TYPE = 'PDPA_SEND_EGG'
          AND p.APP_ID = RA.APPLICATION_ID
          AND p.ACTIVE = 1
    ),
    CreateDate = RA.CREATE_DATE,
    CreateBy = RA.CREATE_BY,
    CreateByName = RA.FIRST_NAME + ' ' + RA.LAST_NAME,
    CreateByEmail = ct.EMAIL_ADDRESS,
    ConsentLotus = (
        SELECT TOP (1) p.AGREE_FLAG
        FROM [dbo].[R_APP_PERSONAL_DATA_PROTEC] p
        WHERE p.PERSONAL_DATA_TYPE = 'CONSENT_LOTUS'
          AND p.APP_ID = RA.APPLICATION_ID
          AND p.ACTIVE = 1
    ),
    ConsentNCB = (
        SELECT TOP (1) p.AGREE_FLAG
        FROM [dbo].[R_APP_PERSONAL_DATA_PROTEC] p
        WHERE p.PERSONAL_DATA_TYPE = 'CONSENT_NCB'
          AND p.APP_ID = RA.APPLICATION_ID
          AND p.ACTIVE = 1
    ),
    ConsentTRUE = (
        SELECT TOP (1) p.AGREE_FLAG
        FROM [dbo].[R_APP_PERSONAL_DATA_PROTEC] p
        WHERE p.PERSONAL_DATA_TYPE = 'CONSENT_TRUE'
          AND p.APP_ID = RA.APPLICATION_ID
          AND p.ACTIVE = 1
    )
FROM [dbo].[R_APPLICATION] RA
INNER JOIN [dbo].[M_CUST_CUSTOMER] ct
    ON RA.CUSTOMER_ID = ct.CUSTOMER_ID


-- dbo.V_EGG_PERSON

CREATE   VIEW [dbo].[V_EGG_PERSON]
AS
SELECT
	 PERSON_ID							= MC.CUSTOMER_ID,
     APP_ID								= APP.APPLICATION_ID,
     PRODUCT_ID							= MO.ASSET_ID,
     CIF_PERSON_ID						= NULL,
     JURISTIC_ID						= NULL,
     FLAG_GUARANTOR						= NULL,
     PREFIX								= MC.TITLE_ID,
     PREFIX_OTHER						= NULL,
     FIRST_NAME							= APP.FIRST_NAME,
     LAST_NAME							= APP.LAST_NAME,
     CARD_CODE							= MC.IDENTITY_TYPE_ID,
     TAX_ID								= MC.ID_CARD_NO,
     STUDENT_ID							= NULL,
     BIRTHDAY							= MC.BIRTHDATE,
     AGE								= DATEDIFF(YEAR, MC.BIRTHDATE, GETDATE())
										 - CASE
											 WHEN MONTH(GETDATE()) < MONTH(MC.BIRTHDATE)
												  OR (MONTH(GETDATE()) = MONTH(MC.BIRTHDATE) AND DAY(GETDATE()) < DAY(MC.BIRTHDATE))
											 THEN 1 ELSE 0
										   END,
     CUSTOMER_TYPE						= MC.CUSTOMER_TYPE_ID,
     SEX								= MC.GENDER_ID,
     IDCARD_REGIS_DATE					= NULL,
     IDCARD_EXPIRE_DATE					= NULL,
     IDCARD_REGIS_BY					= NULL,
     NATIONALITY_CODE					= MC.NATIONALITY_ID,
     CITIZEN_CODE						= NULL,
     MARITAL_STATUS						= MC.MARITAL_STATUS_ID,
     NUMBER_CHILDREN					= NULL,
     STUDY_CHILD						= NULL,
     PHONE								= MP.NUMBER,
     EMAIL								= MC.EMAIL_ADDRESS,
     LINEID								= MC.LINE_ID,
     FACEBOOK							= MC.FACE_BOOK_ID,
     OCCUPATION_CODE					= OC.OCCUPATION_TYPE_ID,
     OCCUPATION_CODE_OTHER				= NULL,
     UNIVERSITY_PROVINCE				= NULL,-- CU.PROVINCE_ID,
     UNIVERSITY_DISTRICT				= NULL,--CU.DISTRICT_ID,
     UNIVERSITY_NAME					= NULL,--CU.UNIVERSITY_NAME,
     UNIVERSITY_OTHER					= NULL,
     CAMPUS_NAME						= NULL,
     FACULTY_NAME						= NULL,--CA.FACULTY_NAME,
     FACULTY_OTHER						= NULL,
     SUBJECT							= NULL,
     LEVEL_TYPE							= MC.EDUCATION_ID,
     U_LEVEL							= NULL,
     LOAN_KYS							= NULL,
     OFFICE_NAME						= NULL,
     BUSINESS_TYPE						= OC.BUSINESS_TYPE_ID,
     OFFICE_POSITION					= OC.JOB_POSITION,
     OFFICE_LEVEL						= NULL,
     OFFICE_YEAR						= OC.DURATION_YEAR,
     OFFICE_MONTH						= OC.DURATION_MONTH,
     OFFICE_PHONE						= NULL,
     OFFICE_PHONE_EXTEN					= NULL,
     INCOME_TYPE						= OC.INCOME_SOURCE_TYPE,
     MAIN_INCOME						= OC.SALARY,
     EXPENSE							= OC.OTHER_EXPENSE,
     OTHER_INCOME						= OC.OTHER_INCOME,
     SOURCE_INCOME						= OC.INCOME_SOURCE,
     SOURCE_OTHER_INCOME				= NULL,
     SPOUSE_TITLE						= NULL,
     SPOUSE_FIRSTNAME					= NULL,
     SPOUSE_LASTNAME					= NULL,
     SPOUSE_OCCUPATION					= NULL,
     SPOUSE_OFFICE_NAME					= NULL,
     SPOUSE_BUSINESS_SIZE				= NULL,
     SPOUSE_OFFICE_POSITION				= NULL,
     SPOUSE_OFFICE_LEVEL				= NULL,
     SPOUSE_OFFICE_YEAR					= NULL,
     SPOUSE_MAIN_INCOME					= NULL,
     SPOUSE_EXPENSE						= NULL,
     SPOUSE_OTHER_INCOME				= NULL,
     S_SOURCE_OTHER_INCOME				= NULL,
     RELATION_REFERENCE					= NULL,
     RELATION_REF_DES					= NULL,
     REF_TAX_ID							= NULL,
     REF_TITLE							= NULL,
     REF_TITLE_OTHER					= NULL,
     REF_FIRSTNAME						= NULL,
     REF_LASTNAME						= NULL,
     REF_BIRTHDAY						= NULL,
     REF_AGE							= NULL,
     REF_OCCUPATION						= NULL,
     REF_OFFICE_NAME					= NULL,
     REF_BUSINESS_SIZE					= NULL,
     REF_OFFICE_POSITION				= NULL,
     REF_OFFICE_LEVEL					= NULL,
     REF_OFFICE_YEAR					= NULL,
     REF_MAIN_INCOME					= NULL,
     REF_EXPENSE						= NULL,
     REF_OTHER_INCOME					= NULL,
     REF_SOURCE_OTHER_INCOME			= NULL,
     REF_PHONE							= NULL,
     REF_EMAIL							= NULL,
     REF_LINEID							= NULL,
     REF_FACEBOOK						= NULL,
     CREATE_DATE						= MC.CREATE_DATE,
     UPDATE_DATE						= MC.UPDATE_DATE,
     NAME_MAKE							= NULL,
     PHONE_SECOND						= NULL,
     REF_PHONE_SECOND					= NULL,
     Disease_ID							= NULL,
     Narcotic_ID						= NULL,
     Acknowledge_ID						= APP.ACKNOWLEDGE_ID,
     PREFIX_

-- dbo.V_EGG_REPAYMENT

CREATE   VIEW [dbo].[V_EGG_REPAYMENT]
AS
--MT_REPAY_TYPE	REPAY_TYPE_NAME
--1	เงินดาวน์
--2	ค่างวดเช่าซื้อ
--3	ค่าเบี้ยปรับ
--4	ค่าติดตามทวงถาม
--5	ค่าเช่าซื้อ
SELECT
    REPAY_ID = rc.Receipt_STMDId ,
    CONTRACT_ID = rc.Receipt_ContractId,
    CUSTOMER_CARD_ID = null,
    APP_ID = con.APPLICATION_ID ,
    INVOICE_ID = null, -- รอเพิ่ม
    STATUS_ID = 33, -- complete
    APPLICATION_NUMBER = con.APP_CODE,
    CONTRACT_NUMBER = con.CONT_CODE,
    CUSTOMER_NAME = con.FIRST_NAME+' '+ISNULL(con.LAST_NAME,''),
    REPAY_TYPE = 2,
    RECEIPT_NUMBER = rc.Receipt_No,
    TAX_NUMBER = inv.Invoice_No,
    PHY_NUMBER = null,
    CREDIT_NOTE_NUMBER = null,
    PAY_TYPE = 1,
    MAKE_DATE = GETDATE(),
    REPAY_DATE = RC.Receipt_ReconcileDate,
    REPAY_NAME =  con.FIRST_NAME+' '+ISNULL(con.LAST_NAME,''),
    REPAY_PENALTY = 0,
    REPAY_COLLECT = 0,
    REPAY_AMOUNT = RC.Receipt_Amount,
    REPAY_WHT = 0,
    REPAY_VAT = RC.Receipt_VatAmount,
    REPAY_DISCOUNT = 0,
    REPAY_SUM_AMOUNT = RC.Receipt_TotalAmount,
    DES_SUM_AMT = null,
    PAY_DATE = RC.Receipt_Date,
    PAY_NAME =  con.FIRST_NAME+' '+ISNULL(con.LAST_NAME,''),
    PAY_PENALTY = null ,
    PAY_COLLECT = null,
    PAY_AMT= RC.Receipt_Amount,
    PAY_VAT= RC.Receipt_VatAmount,
    PAY_DISCOUNT = 0,
    PAY_SUM_AMT = RC.Receipt_TotalAmount,
    INSTALL = TMP.TPL_Period,
    OVER_AMT = null,
    LACK_AMT  = null,
    PENALTY_WAVE_AMT = null,
    COLLECT_WAVE_AMT = null,
    RESERVE_AMOUNT = null,
    FLAG_RESERVE = null,
    USE_RESERVE_AMT = null,
    FLAG_EARLY_CLOSE = null,
    CREATE_DATE  = RC.Receipt_CreateDate,
    UPDATE_DATE = RC.Receipt_UpdateDate,
    NAME_MAKE = RC.Receipt_CreateBy
FROM [dbo].[CASH_RECEIVE_T_RECEIPT] RC
INNER JOIN [dbo].[R_CONTRACT] CON
ON rc.Receipt_ContractId = con.CONTRACT_ID
LEFT JOIN [dbo].[CASH_RECEIVE_TEMPLATE] as TMP
ON tmp.TPL_ReceiptNo = RC.Receipt_No
LEFT JOIN [dbo].[CASH_RECEIVE_T_INVOICE] as INV
ON INV.Invoice_No = TMP.TPL_InvoiceNo


-- dbo.V_EGG_Temp_History_OD

CREATE   VIEW [dbo].[V_EGG_Temp_History_OD]
AS
--INSERT INTO @tableStatus VALUES	(43	,1,	'Overdue 1',	'ลูกหนี้เกินกำหนดชำระ 1 เดือน')
--INSERT INTO @tableStatus VALUES	(44	,2,	'Overdue 2',	'ลูกหนี้เกินกำหนดชำระ 2 เดือน')
--INSERT INTO @tableStatus VALUES	(45	,3,	'Overdue 3',	'ลูกหนี้เกินกำหนดชำระ 3 เดือน')
--INSERT INTO @tableStatus VALUES	(46	,4,	'Overdue 4',	'ลูกหนี้เกินกำหนดชำระ 4 เดือน')
--INSERT INTO @tableStatus VALUES	(47	,5,	'Overdue 5',	'ลูกหนี้เกินกำหนดชำระ 5 เดือน')
--INSERT INTO @tableStatus VALUES	(48	,6,	'Overdue 6',	'ลูกหนี้เกินกำหนดชำระ 6 เดือน')

	SELECT
        ID  = 0,
        CONTRACT_ID  = CON.CONTRACT_ID,
        DATA_DATE = GETDATE(),
        STATUS_ID  =  (CASE  WHEN OVER_DUE_PERIOD = 1 THEN 43
							WHEN OVER_DUE_PERIOD = 2 THEN 44
							WHEN OVER_DUE_PERIOD = 3 THEN 45
							WHEN OVER_DUE_PERIOD = 5 THEN 46
							WHEN OVER_DUE_PERIOD = 5 THEN 47
							WHEN OVER_DUE_PERIOD = 6 THEN 48 END),
        APP_ID  = CON.APPLICATION_ID,
        PERSON_ID  = CON.CUSTOMER_ID,
        P_BRANCH_ID = CON.COMP_BRANCH_CODE,
        EMP_ID = null,
        CIF_PERSON_ID = CON.CUSTOMER_ID,
        PRODUDCT_ID = NULL,
        REPAY_ID  = NULL,
        APPLICATION_NUMBER = CON.APP_CODE,
        CONTRACT_NUMBER  = CON.CONT_CODE,
        CUSTOMER_NAME  = CON.FIRST_NAME+' '+CON.LAST_NAME ,
        INSTALL  = INS.START_OVER_DUE,
        PAY_DATE = null,
        REPAY_DATE = null,
        MAKE_DATE = null,
        FLAG_EARLY_CLOSE= null,
        CONTRACT_START =  CON.CONTRACT_DATE,
        CONTRACT_END = CON.MATURITY_DATE,
        PERIOD_DATE  = CON.FIRST_PAYMENT_DATE,
        INSTALL_NUM_FINAL = NULL,
        OVERDUE = INS.OVER_DUE_PERIOD,
        CREATE_DATE = GETDATE(),
        UPDATE_DATE= GETDATE(),
        NAME_MAKE  = 'SYSTEM',
        OUTSTD_SUM_PRINCIPLE = INS.OUTSTD_SUM_PRINCIPLE,
        OUTSTD_SUM_INTEREST  = INS.OUTSTD_SUM_INTEREST,
        OUTSTD_SUM_VAT  = INS.OUTSTD_SUM_VAT,
		OVER_DUE_DAY = INS.OVER_DUE_DAY

	FROM [dbo].[R_CONTRACT] as CON
	OUTER APPLY (
		 SELECT
			 OUTSTD_SUM_PRINCIPLE = SUM(InsD_InstallmentExVat) - SUM(InsD_InterestBalance),
			 OUTSTD_SUM_INTEREST =  SUM(InsD_InstallmentExVat) - SUM(InsD_PrincipalBalance),
			 OUTSTD_SUM_VAT =  SUM(InsD_VatBalance) ,
			 OVER_DUE_PERIOD = MIN(h.Ins_CurrentPeriod+1),
			 OVER_DUE_DATE = d.InsD_DueDate,
			 START_OVER_DUE = MIN(InsD_Period),
			 CONTRACT_ID = d.InsD_ContractId ,
			 OVER_DUE_DAY = DATEDIFF(day, MIN(InsD_DueDate),GETDATE()) ,
			 DUE_DATE = d.InsD_DueDate
			 FROM [dbo].[CASH_RECEIVE_INSTALLMENT_DETAIL] AS d
			 LEFT JOIN [dbo].[CASH_RECEIVE_INSTALLMENT] as  h
			 on d.InsD_ContractId = h.Ins_ContractId
			 where  d.InsD_Period > 0
			AND d.InsD_ContractId = CON.CONTRACT_ID
			AND ISNULL(d.InsD_FlagMatch,0) = 0
			AND d.InsD_DueDate < GETDATE()
			GROUP  BY d.InsD_ContractId ,d.InsD_DueDate
	) AS INS
	WHERE  CON.CONTRACT_DATE <= DATEADD(MONTH,-1,GETDATE())
	AND INS.OVER_DUE_DAY > 0
	AND CON.STATUS = 'ACT'


-- dbo.V_EGG_PRODUCT

CREATE   VIEW [dbo].[V_EGG_PRODUCT]
AS
SELECT
    PRODUCT_ID = MS.ASSET_ID,
    APP_ID = RA.APPLICATION_ID,
    QUOTATION_ID = RA.QUOTATION_ID,
    PRODUCT_CODE = NULL,
    PRODUCT_TYPE = MS.PRODUCT_TYPE_ID,
    PRODUCT_CATEGORY = CONVERT(varchar(50), GT.CATEGORY_ID),
    PRODUCT_BAND = MB.BRAND_ID,
    PRODUCT_SERIES = MD.MODEL_ID,
    PRODUCT_SUB_SERIES = CONVERT(varchar(50), MD.SERIES_ID),
    PRODUCT_COLOR = MD.COLOR_ID,
    SERIAL_NUMBER = MS.SERIAL_NO,
    MODEL_NAME = MD.MODEL_NAME,
    MODEL_NUMBER = MD.MODEL_CODE,
    NAME_MAKE = NULL,
    DESCRIPTION = NULL,
    PROD_PRICE = MS.PRICE_EXVAT,
    PROD_VAT = MS.PRICE_VAT,
    PROD_SUM_PRICE = MS.PRICE_TOTAL,
    DOWN_PERCENT = HP.DOWN_PERCENT,
    DOWN_AMT = HP.DOWN_AMOUNT - HP.DOWN_AMT_VAT,
    DOWN_VAT = HP.DOWN_AMT_VAT,
    DOWN_SUM_AMT = HP.DOWN_AMT_TOTAL,
    HP_AMT = HP.LOAN_AMT_EXVAT,
    HP_INVEST_AMT = HP.LOAN_AMT_EXVAT,
    INTEREST_FLAT = HP.INTEREST_RATE_PER_MONTH,
    INTEREST_EFFECTIVE = HP.EFFECTIVE_RATE_PER_MONTH,
    INSTALL_NUM = HP.PERIOD_PAYMENT,
    INTEREST_AMT = HP.INTEREST_EXVAT,
    HP_SUM = NULL,
    INSTALL_NUM_FINAL = HP.PERIOD_PAYMENT,
    INSTALL_AMT = HP.INSTALLMENT_EXVAT,
    INSTALL_AMT_FINAL = HP.INSTALLMENT_EXVAT,
    INSTALL_VAT = HP.INSTALLMENT_VAT,
    INSTALL_VAT_FINAL = HP.INSTALLMENT_VAT,
    INSTALL_SUM = HP.INSTALLMENT_TOTAL,
    INSTALL_SUM_FINAL = HP.INSTALLMENT_TOTAL,
    HP_VAT_SUM = HP.HP_AMT_TOTAL,
    PAY_DOWN_TYPE = NULL,
    DUEDATE_NUM = NULL,
    FRIST_PAY_DATE = RA.FIRST_PAYMENT_DATE,
    ACS_ID = (
        SELECT TOP (1) aipf.ASSET_ID
        FROM [dbo].[COMMON_M_ASSETS_INFORMATION_PFUND] aipf
        WHERE aipf.MODELNUMBER = MS.ACCESSORY_SKU
        ORDER BY aipf.ASSET_ID DESC
    ),
    ACS_DES = NULL,
    ACS_PRICE = MS.ACCESSORY_SUM_AMT,
    ACS_VAT = (MS.ACCESSORY_SUM_AMT * 7 / 107),
    ACS_SUM = MS.ACCESSORY_SUM_AMT - (MS.ACCESSORY_SUM_AMT * 7 / 107),
    INSURE_ID = MS.INSURE_ID,
    INSURE_DES = NULL,
    INSURE_SUM = MS.INSURE_SUM_AMT,
    PROD_TOTAL = HP.PRODUCT_PRICE_EXVAT,
    PROD_TOTAL_VAT = HP.PRODUCT_PRICE_VAT,
    PROD_TOTAL_AMT = HP.PRODUCT_PRICE_TOTAL,
    Tradein_AMT = MS.TRADE_IN_AMOUNT,
    CREATE_DATE = RA.CREATE_DATE,
    UPDATE_DATE = RA.UPDATE_DATE,
    DELIVERY_ID = NULL,
    REMARK = RA.REMARK,
    DEFAULT_DOWN_PERCENT = NULL,
    Icare_Des = NULL,
    Icare_Percent = NULL,
    Icare_Price = MS.ICARE_SUM_AMT,
    INTERST_TOTAL = HP.INTEREST_AMT_TOTAL,
    INTEREST_VAT = HP.INTEREST_VAT,
    DOWN_SUM_VAT = NULL,
    DOWN_SUM_TOTAL = NULL,
    DOWN_PAY_AMT = HP.DOWN_AMT_TOTAL - ISNULL(MS.TRADE_IN_AMOUNT, 0),
    AMT_PERCENT = NULL,
    TYPE_LOAN_HP = NULL,
    FEE_TOTAL_AMT = NULL,
    FEE_TOTAL = NULL,
    FEE_VAT = NULL,
    Balloon_Type = 1,
    TRADE_IN_TYPE = NULL,
    INSTALL_NUM_BALLOON = NULL,
    TRADE_IN_INSTALL = NULL,
    PACKAGE_ID = MS.PRO_SIM_ID,
    PACKAGE_AMT = MS.PRO_SIM_AMOUNT - (MS.PRO_SIM_AMOUNT * 7 / 107),
    PACKAGE_VAT = (MS.PRO_SIM_AMOUNT * 7 / 107),
    PACKAGE_SUM_AMT = MS.PRO_SIM_AMOUNT,
    DISCOUNT_AMT = NULL,
    DISCOUNT_VAT = NULL,
    DISCOUNT_SUM_AMT = NULL,
    TRADE_IN_DISCOUNT_AMT = MS.TRADE_IN_AMOUNT - (MS.TRADE_IN_AMOUNT * 7 / 107),
    TRADE_IN_DISCOUNT_VAT = MS.TRADE_IN_AMOUNT * 7 / 107,
    TRADE_IN_DISCOUNT_SUM_AMT = MS.TRADE_IN_AMOUNT,
    MT_CUSTOMER_SIM_ID = MS.PRO_SIM_ID,
    DISCOUNT_OTHER = NULL,
    FLAG_IS_NOTEBOOK = CASE WHEN MD.MODEL_TYPE = 'Laptop' THEN 1 ELSE NULL END,
    FLAG_IS_DEALER = IQ.FLAG_IS_DEALER
FROM [dbo].[R_APPLICATION] RA
LEFT JOIN [dbo].[M_ASSET_OTHER] MS
    ON RA.CUSTOMER_ID = MS.CUSTOMER_ID
LEFT JOIN [dbo].[R_APP_HP] HP
    ON RA.APPLICATION_ID = HP.APPLICATION_ID
LEFT JOIN [dbo].[M_BRAND] MB
    ON MS.BRAND_ID = MB.BRAND_ID
LEFT JOIN [dbo].[M_MODEL] MD
    ON MS.MODEL_ID = MD.MODEL_ID
LEFT JOIN [dbo].[MT_CATEGORY] GT
    ON GT.CATEGORY_CODE = MB.CATEGORY_CODE
OUTER APPLY (
    SELECT TOP (1) iq.FLAG_IS_D