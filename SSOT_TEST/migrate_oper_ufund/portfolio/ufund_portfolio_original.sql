-- ต้นฉบับ: query portfolio สัญญา UFUND ของทีม (ได้รับ 26 พ.ย. 2026) · ปลายทาง [Public-Zone].Operation.Ufund_Portfolio
-- ตรวจ 26 พ.ย. 2026: ทุก join เป็น 1 ต่อ 1 (R_CONTRACT 515,184 = R_CONT_ASSET · M_ASSET_OTHER / M_MODEL / M_BRAND / CASH_RECEIVE_T_Contract / CASH_RECEIVE_Installment ไม่มีคีย์ซ้ำ) → ไม่เบิ้ล
DECLARE @Today DATE = CAST(GETDATE() AS DATE);

SELECT
    c.CONT_CODE as contract_no,
    c.CONTRACT_ID as contract_id,
    c.APPLICATION_ID,
    m.MODEL_NAME as approve_model,
    b.BRAND_CODE as approve_model_brand,
    CONCAT(c.status,' ',c.sub_status) as contract_status_id,


        CASE
        WHEN c.sub_status = '208' THEN 'Write Off'
        WHEN c.status = 'TEM' THEN 'Terminate'
        WHEN c.status = 'CLS' THEN 'Close'
        WHEN c.status = 'ACT' THEN
            CASE
               WHEN ri.Ins_NextDueDate IS NULL
                     AND ISNULL(i.PAID_INSTALLMENT, 0) >= ri.Ins_EndPeriod
                     THEN 'Current'
                WHEN nd.NextDueDate_Calc IS NULL THEN 'No Data'
                WHEN od.Days_Overdue < 30    THEN 'Current'
                WHEN od.Days_Overdue >= 180      THEN 'OD6'
                ELSE CONCAT('OD', FLOOR(od.Days_Overdue / 30.0))
            END
        ELSE CONCAT('Other (', c.status, ')')
    END AS contract_status_desc,

    --ri.Ins_NextDueDate,
    --nd.NextDueDate_Calc,

    --CASE WHEN ri.Ins_NextDueDate IS NULL
              --AND nd.NextDueDate_Calc IS NOT NULL
         --THEN 'Y' ELSE 'N' END       AS IS_CALC_DUE,
    --od.Days_Overdue,

    r.Contract_InstallmentPerPeriod as installment_per_period,
    ISNULL(i.TOTAL_DEBT, 0) as total_outstanding,
    ISNULL(i.TOTAL_PRINCIPAL, 0) as total_principle,
    ISNULL(i.TOTAL_INTEREST, 0) as total_interest,
    ISNULL(i.TOTAL_VAT, 0) as total_vat,
    r.Contract_TotalPeriod as total_number_of_period,
    ri.Ins_InstallmentReceived as paid_outstanding,
    ri.Ins_PrincipalReceived as paid_principle,
    ri.Ins_InterestReceived as paid_interest,
    ri.Ins_VatReceived as paid_vat,
    ISNULL(i.PAID_INSTALLMENT, 0)   AS paid_number_of_period ,
    ISNULL(i.UNPAID_TOTAL, 0)   as remaining_outstanding,
    ISNULL(i.UNPAID_PRINCIPAL, 0) as remaining_principle,
    ISNULL(i.UNPAID_INTEREST, 0) as remaining_interest,
    ISNULL(i.UNPAID_VAT, 0) as remaining_vat,
    ISNULL(i.UNPAID_INSTALLMENT, 0) AS remaining_number_of_period,
    ri.Ins_NextDueDate as period_due_date,
    ri.Ins_PenaltyTotalAmount as cumulative_penalty_amt,
    ISNULL(i.Fee_Amount, 0)      AS cumulative_follow_up_amt ,
    ri.Ins_PenaltyTotalReceived as cumulative_penalty_amt_actual,
    ISNULL(i.follow_up_amt, 0) AS cumulative_follow_up_amt_actual,
    c.CONTRACT_CLOSED_DATE as contract_close_date --,
    --c.Contract_WriteOff_Date
FROM [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[R_CONTRACT] c
LEFT JOIN [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[R_CONT_ASSET] a
       ON a.CONTRACT_ID = c.CONTRACT_ID
LEFT JOIN [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[M_ASSET_OTHER] ao
       ON ao.asset_id = a.asset_id
LEFT JOIN [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[M_MODEL] m
       ON m.MODEL_ID = ao.MODEL_ID
LEFT JOIN [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[M_BRAND] b
       ON b.BRAND_ID = m.BRAND_ID
LEFT JOIN  [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[CASH_RECEIVE_T_Contract] r
       ON r.CONTRACT_ID = c.CONTRACT_ID
LEFT JOIN  [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[CASH_RECEIVE_Installment] ri
       ON ri.Ins_ContractId = c.CONTRACT_ID
OUTER APPLY (
    SELECT
        SUM(CASE WHEN d.InsD_InstallmentBalance = 0 THEN 1 ELSE 0 END) AS PAID_INSTALLMENT,
        SUM(CASE WHEN d.InsD_InstallmentBalance > 0 THEN 1 ELSE 0 END) AS UNPAID_INSTALLMENT,
        sum(d.InsD_LetterFee_Amount) as Fee_Amount,
        sum(d.InsD_LetterFee_Received) as follow_up_amt,

        SUM(ISNULL(InsD_Principal, 0)) AS TOTAL_PRINCIPAL,
        SUM(ISNULL(InsD_Vat, 0))       AS TOTAL_VAT,
        SUM(ISNULL(InsD_Interest, 0))  AS TOTAL_INTEREST,
        SUM(ISNULL(InsD_Principal, 0) + ISNULL(InsD_Vat, 0) + ISNULL(InsD_Interest, 0)) AS TOTAL_DEBT,

        SUM(CASE WHEN InsD_InstallmentBalance > 0 THEN ISNULL(InsD_Principal, 0) ELSE 0 END) AS UNPAID_PRINCIPAL,
        SUM(CASE WHEN InsD_InstallmentBalance > 0 THEN ISNULL(InsD_Vat, 0)       ELSE 0 END) AS UNPAID_VAT,
        SUM(CASE WHEN InsD_InstallmentBalance > 0 THEN ISNULL(InsD_Interest, 0)  ELSE 0 END) AS UNPAID_INTEREST,
        SUM(CASE WHEN InsD_InstallmentBalance > 0
                 THEN ISNULL(InsD_Principal, 0) + ISNULL(InsD_Vat, 0) + ISNULL(InsD_Interest, 0)
                 ELSE 0 END)                                                  AS UNPAID_TOTAL

    FROM [ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].[CASH_RECEIVE_Installment_Detail] d
    WHERE d.InsD_ContractId = c.CONTRACT_ID
) i

CROSS APPLY (
    SELECT COALESCE(
        ri.Ins_NextDueDate,
        CASE
            WHEN ri.Ins_FirstDueDate IS NULL THEN NULL
            WHEN ISNULL(i.PAID_INSTALLMENT, 0) >= ri.Ins_EndPeriod THEN NULL
            ELSE DATEADD(MONTH, ISNULL(i.PAID_INSTALLMENT, 0), ri.Ins_FirstDueDate)
        END
    ) AS NextDueDate_Calc
) nd




CROSS APPLY (
    SELECT CASE
               WHEN ri.Ins_NextDueDate < @Today
               THEN DATEDIFF(DAY, ri.Ins_NextDueDate, @Today)
               ELSE 0
           END AS Days_Overdue
) od
