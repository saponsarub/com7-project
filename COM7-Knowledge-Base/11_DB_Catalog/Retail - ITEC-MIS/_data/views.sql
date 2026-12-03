-- ci.monthly_item_inventory_itec
-------------------------------------------------------------------Monthly_Inventory-------------------------------------------------------------------
create view ci.monthly_item_inventory_itec

as

select   cast(BASE.AS_OF_DATE as date) as AS_OF_DATE
        ,cast(base.STOCK_MONTH_YEAR as varchar(7)) as STOCK_MONTH_YEAR
        ,cast(base.BRANCH_ID as int) as BRANCH_ID
        ,cast(base.PRODUCT_ID as varchar(40)) as PRODUCT_ID
        ,cast(isnull(base.NO_OF_INVENTORY_UNIT,0) as int) as NO_OF_INVENTORY_UNIT

from
(select 
		aa.OnHandAsOf as AS_OF_DATE
		,aa.STOCK_MONTH_YEAR
		,aa.Branch as BRANCH_ID
		,aa.[Product] as PRODUCT_ID
		,sum(aa.Qty) as NO_OF_INVENTORY_UNIT
from
(select 
		a.OnHandAsOf
		,a.Branch
		,a.[Product]
		,(cast(month(cast(a.OnHandAsOf as date)) as varchar(2))+'-'+cast(year(cast(a.OnHandAsOf as date)) as varchar(4))) as STOCK_MONTH_YEAR
		,a.Qty
from [_db1_3f9c2a7e-8b41-4d6f-9c25-1a7e5c0d2b8f].[rpt].[onhandendmonth_itec] a) as aa
group by aa.OnHandAsOf
		,aa.STOCK_MONTH_YEAR
		,aa.Branch
		,aa.[Product]) base





-- ci.clean_brand_itec
create view ci.clean_brand_itec
as

SELECT Brand, ISNULL(CLEAN_BRAND, 'Unknown') AS CLEAN_BRAND
FROM     (SELECT Brand, trim(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(Brand, 'TRUE-', ''), 'TRUE_', ''), 'iphone', 'APPLE'), 'true - ', ''), 'ipad', 'APPLE'), 'ISTUDIO', 
                                    'APPLE')) AS CLEAN_BRAND
                  FROM      (SELECT DISTINCT isnull(a.Brand,'Unknown') as Brand
                                     FROM      rpt.dim_item_itec AS a) AS aa) AS aaa





                     

-- ci.clean_branch

create view ci.clean_branch
as

SELECT aa.OpenedDate, aa.ClosedDate, aa.Branch AS Branch_ID, aa.BranchType, aa.BranchName, REPLACE(REPLACE(REPLACE(REPLACE(aa.BranchName, N'ปิด', ''), N'ยกเลิก', ''), 
                  N'ว่าง', ''), 'close', '') AS CleanBranchName, aa.Address, aa.Province_EN, aa.SALE_CHANNEL, aa.SHOP_BRAND, aa.SHOP_TYPE, aa.SHOP_TYPE_BRAND, aa.CLEAN_PROVINCE, 
                  aa.BRANCH_STATUS, b.Region_EN, b.Province_TH, b.Region_TH
FROM     (SELECT OpenedDate, ClosedDate, Branch, BranchType, BranchName, Address, Province as Province_EN, CASE WHEN a.BranchType = 'Online' OR
                                    a.BranchType = 'Ecommerce' THEN 'Online' ELSE 'Physical' END AS SALE_CHANNEL, CASE WHEN a.BranchType LIKE '%Banana%' OR
                                    a.BranchType LIKE '%BNN%' THEN 'BaNANA' WHEN a.BranchType LIKE '%BN Sure%' THEN 'BaNANA Sure' WHEN a.BranchType IS NULL 
                                    THEN 'NA' ELSE a.BranchType END AS SHOP_BRAND, CASE WHEN a.[Address] LIKE N'%เซ็นทรัล%' OR
                                    a.[Address] LIKE N'%เซนทรัล%' OR
                                    a.[Address] LIKE '%Central%' THEN 'In Mall' WHEN a.[Address] LIKE N'%โรบินสัน%' THEN 'In Mall' WHEN a.[Address] LIKE N'%พันธุ์ทิพ%' OR
                                    a.[Address] LIKE '%panthip%' THEN 'In Mall' WHEN a.[Address] LIKE N'%เซียร์%' OR
                                    a.[Address] LIKE '%zeer%' THEN 'In Mall' WHEN a.[Address] LIKE N'%ตึกคอม%' THEN 'In Mall' WHEN a.[Address] LIKE N'%ฟอร์จูน%' OR
                                    a.[Address] LIKE '%fortune%' THEN 'In Mall' WHEN a.[Address] LIKE N'%เสรีเซ็นเตอร์%' THEN 'In Mall' WHEN a.[Address] LIKE N'%โลตัส%' OR
                                    a.[Address] LIKE '%lotus%' THEN 'In Mall' WHEN a.[Address] LIKE N'%แพชชั่น ช้อปปิ้ง%' THEN 'In Mall' WHEN a.[Address] LIKE N'%ฮาร์เบอร์มอลล์%' OR
                                    a.[Address] LIKE '%habour mall%' THEN 'In Mall' WHEN a.[Address] LIKE N'%ไอทีมอลล์%' OR
                                    a.[Address] LIKE '%it mall%' THEN 'In Mall' WHEN a.[Address] LIKE N'%พาราไดซ์%' OR
                                    a.[Address] LIKE '%paradise%' THEN 'In Mall' WHEN a.[Address] LIKE N'%แหลมทอง%' THEN 'In Mall' WHEN a.[Address] LIKE N'%หลักสี่ พลาซ่า%' THEN 'In Mall' WHEN a.[Address]
                                     LIKE N'%ศูนย์การค้า%' THEN 'In Mall' WHEN a.[Address] LIKE N'%เดอะมอลล์%' OR
                                    a.[Address] LIKE '%the mall%' THEN 'In Mall' WHEN a.[Address] LIKE N'%ซีคอน%' OR
                                    a.[Address] LIKE '%seacon%' THEN 'In Mall' WHEN a.[Address] LIKE N'%โฮมโปร%' OR
                                    a.[Address] LIKE '%home pro%' OR
                                    a.[Address] LIKE '%homepro%' THEN 'In Mall' WHEN a.[Address] LIKE N'%แฟชั่นไอส์แลน%' OR
                                    a.[Address] LIKE '%fashion island%' OR
                                    a.[Address] LIKE '%fashionisland%' THEN 'In Mall' WHEN a.[Address] LIKE N'%บิ๊กซี%' OR
                                    a.[Address] LIKE '%bigc%' OR
                                    a.[Address] LIKE '%big c%' THEN 'In Mall' WHEN a.[Address] LIKE N'%ฟิวเจอร์พาร์ค%' OR
                                    a.[Address] LIKE '%futurepark%' OR
                                    a.[Address] LIKE '%future park%' THEN 'In Mall' WHEN a.[Address] LIKE N'%ไอทีพลาซ่า%' OR
                                    a.[Address] LIKE '%itplaza%' OR
                                    a.[Address] LIKE '%it plaza%' THEN 'In Mall' WHEN a.[Address] LIKE N'%เมกะ บางนา%' OR
                                    a.[Address] LIKE '%mega bangna%' OR
                                    a.[Address] LIKE '%megabangna%' THEN 'In Mall' WHEN a.[Address] LIKE N'%สยามดิสคัพเวอร์รี่%' THEN 'In Mall' WHEN a.[Address] LIKE N'%พารากอน%' THEN 'In Mall' WHEN
                                     a.[Address] LIKE N'%เทอร์มินอล%' THEN 'In Mall' WHEN a.[Address] LIKE N'%อิมพีเรียล%' THEN 'In Mall' WHEN a.[Address] LIKE N'%มาบุญครอง%' THEN 'In Mall' WHEN a.[Address]
                                     LIKE N'%เมญ่า%' THEN 'In Mall' WHEN a.[Address] LIKE N'%เมเจอร์%' THEN 'In Mall' WHEN a.[Address] LIKE N'%เอ็มควอเทีย%' THEN 'In Mall' WHEN a.[Address] LIKE N'%เสามย่าน มิตรทาวน์%'
                                     THEN 'In Mall' WHEN a.[Address] LIKE N'%เท็อปส์%' THEN 'In Mall' WHEN a.[Address] LIKE '%mall%' THEN 'In Mall' WHEN a.[Address] LIKE '%index%' THEN 'In Mall' WHEN
                                     a.[Address] LIKE '%power mall%' THEN 'In Mall' WHEN a.[Address] LIKE N'%มหาวิทยาลัย%' THEN 'In University' WHEN a.[Address] IS NULL 
                                    THEN 'NA' ELSE 'Other & Stan Alone' END AS SHOP_TYPE, CASE WHEN a.[Address] LIKE N'%เซ็นทรัล%' OR
                                    a.[Address] LIKE N'%เซนทรัล%' OR
                                    a.[Address] LIKE '%Central%' THEN 'Central' WHEN a.[Address] LIKE N'%โรบินสัน%' THEN 'Robinson' WHEN a.[Address] LIKE N'%พันธุ์ทิพ%' OR
                                    a.[Address] LIKE '%panthip%' THEN 'Panthip' WHEN a.[Address] LIKE N'%เซียร์%' OR
                                    a.[Address] LIKE '%zeer%' THEN 'Zeer' WHEN a.[Address] LIKE N'%ตึกคอม%' THEN 'TukCom' WHEN a.[Address] LIKE N'%ฟอร์จูน%' OR
                                    a.[Address] LIKE '%fortune%' THEN 'Fortune Town' WHEN a.[Address] LIKE N'%เสรีเซ็นเตอร์%' THEN 'Others' WHEN a.[Address] LIKE N'%โลตัส%' OR
                                    a.[Address] LIKE '%lotus%' THEN 'Lotus' WHEN a.[Address] LIKE N'%แพชชั่น ช้อปปิ้ง%' THEN 'Others' WHEN a.[Address] LIKE N'%ฮาร์เบอร์มอลล์%' OR
                                    a.[Address] LIKE '%habour mall%' THEN 'Others' WHEN a.[Address] LIKE N'%ไอทีมอลล์%' OR
                                    a.[Address] LIKE '%it mall%' THEN 'Others' WHEN a.[Address] LIKE N'%พาราไดซ์%' OR
                                    a.[Address] LIKE '%paradise%' THEN 'Others' WHEN a.[Address] LIKE N'%แหลมทอง%' THEN 'Others' WHEN a.[Address] LIKE N'%หลักสี่ พลาซ่า%' THEN 'Others' WHEN a.[Address]
                                     LIKE N'%ศูนย์การค้า%' THEN 'Others' WHEN a.[Address] LIKE N'%เดอะมอลล์%' OR
                                    a.[Address] LIKE '%the mall%' THEN 'The Mall' WHEN a.[Address] LIKE N'%ซีคอน%' OR
                                    a.[Address] LIKE '%seacon%' THEN 'ZeCon' WHEN a.[Address] LIKE N'%โฮมโปร%' OR
                                    a.[Address] LIKE '%home pro%' OR
                                    a.[Address] LIKE '%homepro%' THEN 'HomePro' WHEN a.[Address] LIKE N'%แฟชั่นไอส์แลน%' OR
                                    a.[Address] LIKE '%fashion island%' OR
                                    a.[Address] LIKE '%fashionisland%' THEN 'Others' WHEN a.[Address] LIKE N'%บิ๊กซี%' OR
                                    a.[Address] LIKE '%bigc%' OR
                                    a.[Address] LIKE '%big c%' THEN 'Big C' WHEN a.[Address] LIKE N'%ฟิวเจอร์พาร์ค%' OR
                                    a.[Address] LIKE '%futurepark%' OR
                                    a.[Address] LIKE '%future park%' THEN 'Others' WHEN a.[Address] LIKE N'%ไอทีพลาซ่า%' OR
                                    a.[Address] LIKE '%itplaza%' OR
                                    a.[Address] LIKE '%it plaza%' THEN 'Others' WHEN a.[Address] LIKE N'%เมกะ บางนา%' OR
                                    a.[Address] LIKE '%mega bangna%' OR
                                    a.[Address] LIKE '%megabangna%' THEN 'Others' WHEN a.[Address] LIKE N'%สยามดิสคัพเวอร์รี่%' THEN 'Others' WHEN a.[Address] LIKE N'%พารากอน%' THEN 'Siam Paragon'
                                     WHEN a.[Address] LIKE N'%เทอร์มินอล%' THEN 'Terminal 21' WHEN a.[Address] LIKE N'%อิมพีเรียล%' THEN 'Others' WHEN a.[Address] LIKE N'%มาบุญครอง%' THEN 'MBK' WHEN
                                     a.[Address] LIKE N'%เมญ่า%' THEN 'Others' WHEN a.[Address] LIKE N'%เมเจอร์%' THEN 'Major' WHEN a.[Address] LIKE N'%เอ็มควอเทีย%' THEN 'Others' WHEN a.[Address]
                                     LIKE N'%เสามย่าน มิตรทาวน์%' THEN 'Others' WHEN a.[Address] LIKE N'%เท็อปส์%' THEN 'Others' WHEN a.[Address] LIKE '%mall%' THEN 'Others' WHEN a.[Address] LIKE '%index%'
                                     THEN 'Index' WHEN a.[Address] LIKE '%power mall%' THEN 'Others' WHEN a.[Address] LIKE N'%มหาวิทยาลัย%' THEN 'In University' WHEN a.[Address] IS NULL 
                                    THEN 'NA' ELSE 'Other & Stan Alone' END AS SHOP_TYPE_BRAND, CASE WHEN a.[Address] LIKE N'%กรุงเทพมหานคร%' OR
                                    a.[Address] LIKE N'%กรุงเทพ%' OR
                                    trim(replace(a.[Address], '.', '')) LIKE N'%กทม%' OR
                                    a.[Province] LIKE N'%กรุงเทพ%' OR
                                    a.[Province] LIKE 'Bangkok' OR
                                    a.[Address] LIKE N'%พระราม 3%' THEN 'Bangkok' WHEN a.[Address] LIKE N'%กาญจนบุรี%' THEN 'Kanchanaburi' WHEN a.[Address] LIKE N'%จันทบุรี%' THEN 'Chanthaburi'
                                     WHEN a.[Address] LIKE N'%ฉะเชิงเทรา%' THEN 'Chachoengsao' WHEN a.[Address] LIKE N'%ชลบุรี%' THEN 'Chonburi' WHEN a.[Address] LIKE N'%ชัยนาท%' THEN 'Chainat'
                                     WHEN a.[Address] LIKE N'%ตราด%' THEN 'Trat' WHEN a.[Address] LIKE N'%นครนายก%' THEN 'Nakhon Nayok' WHEN a.[Address] LIKE N'%นครปฐม%' THEN 'Nakhon Pathom'
                                     WHEN a.[Address] LIKE N'%นนทบุรี%' OR
                                    a.[Address] LIKE N'%นนบุรี%' OR
                                    a.[Address] LIKE '%Nontha%' OR
                                    a.Province LIKE N'%นนทบุรี%' OR
                                    a.Province LIKE N'%นนบุรี%' OR
                                    a.Province LIKE '%Nontha%' THEN 'Nonthaburi' WHEN a.[Address] LIKE N'%ลพบุรี%' THEN 'Lopburi' WHEN a.[Address] LIKE N'%กำแพงเพชร%' THEN 'Kamphaeng Phet' WHEN
                                     a.[Address] LIKE N'%เชียงราย%' THEN 'Chiang Rai' WHEN a.[Address] LIKE N'%เชียงใหม่%' THEN 'Chiang Mai' WHEN a.[Address] LIKE N'%ตาก%' THEN 'Tak' WHEN a.[Address]
                                     LIKE N'%นครสวรรค์%' THEN 'Nakhon Sawan' WHEN a.[Address] LIKE N'%น่าน%' THEN 'Nan' WHEN a.[Address] LIKE N'%พะเยา%' THEN 'Phayao' WHEN a.[Address] LIKE N'%พิจิตร%'
                                     THEN 'Phichit' WHEN a.[Address] LIKE N'%พิษณุโลก%' THEN 'Phitsanulok' WHEN a.[Address] LIKE N'%เพชรบูรณ์%' THEN 'Phetchabun' WHEN a.[Address] LIKE N'%กาฬสินธุ์%'
                                     THEN 'Kalasin' WHEN a.[Address] LIKE N'%ขอนแก่น%' OR
                                    a.[Address] LIKE '%Khon Kaen%' OR
                                    a.Province LIKE N'%ขอนแก่น%' OR
                                    a.Province LIKE '%Khon Kaen%' THEN 'Khon Kaen' WHEN a.[Address] LIKE N'%นครพนม%' THEN 'Nakhon Phanom' WHEN a.[Address] LIKE N'%นครราชสีมา%' THEN 'Nakhon Ratchasima'
                                     WHEN a.[Address] LIKE N'%บุรีรัมย์%' OR
                                    a.[Address] LIKE '%Burir%' OR
                                    a.[Province] LIKE N'%บุรีรัมย์%' OR
                                    a.[Province] LIKE '%Burir%' THEN 'Buriram' WHEN a.[Address] LIKE N'%บึงกาฬ%' THEN 'Bueng Kan' WHEN a.[Address] LIKE N'%มหาสารคาม%' THEN 'Maha Sarakham' WHEN
                                     a.[Address] LIKE N'%มุกดาหาร%' THEN 'Mukdahan' WHEN a.[Address] LIKE N'%ยโสธร%' THEN 'Yasothon' WHEN a.[Address] LIKE N'%ร้อยเอ็ด%' THEN 'Roi Et' WHEN a.[Address]
                                     LIKE N'%กระบี่%' THEN 'Krabi' WHEN a.[Address] LIKE N'%ชุมพร%' THEN 'Chumphon' WHEN a.[Address] LIKE N'%ตรัง%' THEN 'Trang' WHEN a.[Address] LIKE N'%นครศรีธรรมราช%'
                                     THEN 'Nakhon Si Thammarat' WHEN a.[Address] LIKE N'%ปัตตานี%' THEN 'Pattani' WHEN a.[Address] LIKE N'%พังงา%' THEN 'Phang Nga' WHEN a.[Address] LIKE N'%พัทลุง%'
                                     THEN 'Phatthalung' WHEN a.[Address] LIKE N'%ภูเก็ต%' THEN 'Phuket' WHEN a.[Address] LIKE N'%ยะลา%' THEN 'Yala' WHEN a.[Address] LIKE N'%ระนอง%' THEN 'Ranong'
                                     WHEN a.[Address] LIKE N'%นราธิวาส%' THEN 'Narathiwat' WHEN a.[Address] LIKE N'%สงขลา%' THEN 'Songkhla' WHEN a.[Address] LIKE N'%สตูล%' THEN 'Satun' WHEN a.[Address]
                                     LIKE N'%สุราษฎร์ธานี%' OR
                                    a.[address] LIKE N'%สุราษ%' OR
                                    a.Province LIKE 'Surat' OR
                                    a.Province LIKE N'%สุราษ%' THEN 'Surat Thani' WHEN a.[Address] LIKE N'%ชัยภูมิ%' THEN 'Chaiyaphum' WHEN a.[Address] LIKE N'%เลย%' THEN 'Loei' WHEN a.[Address]
                                     LIKE N'%ศรีสะเกษ%' THEN 'Sisaket' WHEN a.[Address] LIKE N'%สกลนคร%' THEN 'Sakon Nakhon' WHEN a.[Address] LIKE N'%สุรินทร์%' THEN 'Surin' WHEN a.[Address] LIKE
                                     N'%หนองคาย%' THEN 'Nong Khai' WHEN a.[Address] LIKE N'%หนองบัวลำภู%' THEN 'Nong Bua Lamphu' WHEN a.[Address] LIKE N'%อุดรธานี%' THEN 'Udon Thani' WHEN a.[Address]
                                     LIKE N'%อุบลราชธานี%' OR
                                    a.[Address] LIKE N'%อุบลรา%' OR
                                    a.Province LIKE '%Ubon%' OR
                                    a.Province LIKE N'%อุบล%' THEN 'Ubon Ratchathani' WHEN a.[Address] LIKE N'%อำนาจเจริญ%' THEN 'Amnat Charoen' WHEN a.[Address] LIKE N'%แพร่%' THEN 'Phrae' WHEN
                                     a.[Address] LIKE N'%แม่ฮ่องสอน%' THEN 'Mae Hong Son' WHEN a.[Address] LIKE N'%ลำปาง%' THEN 'Lampang' WHEN a.[Address] LIKE N'%ลำพูน%' THEN 'Lamphun' WHEN
                                     a.[Address] LIKE N'%สุโขทัย%' THEN 'Sukhothai' WHEN a.[Address] LIKE N'%อุตรดิตถ์%' THEN 'Uttaradit' WHEN a.[Address] LIKE N'%อุทัยธานี%' THEN 'Uthai Thani' WHEN a.[Address]
                                     LIKE N'%ปทุมธานี%' THEN 'Pathum Thani' WHEN a.[Address] LIKE N'%ประจวบคีรีขันธ์%' OR
                                    a.[Address] LIKE N'%ประจวบ%' OR
                                    a.[Address] LIKE '%Prachuap%' OR
                                    a.[province] LIKE N'%ประจวบ%' OR
                                    a.[province] LIKE '%Prachuap%' THEN 'Prachuap Khiri Khan' WHEN a.[Address] LIKE N'%ปราจีนบุรี%' THEN 'Prachinburi' WHEN a.[Address] LIKE N'%เพชรบุรี%' OR
                                    a.[Address] LIKE '%Phetch%' OR
                                    a.[Province] LIKE N'%เพชรบุรี%' OR
                                    a.[Province] LIKE '%Phetch%' THEN 'Phetchaburi' WHEN a.[Address] LIKE N'%ระยอง%' THEN 'Rayong' WHEN a.[Address] LIKE N'%ราชบุรี%' THEN 'Ratchaburi' WHEN a.[Address]
                                     LIKE N'%สมุทรปราการ%' THEN 'Samut Prakan' WHEN a.[Address] LIKE N'%สมุทรสงคราม%' THEN 'Samut Songkhram' WHEN a.[Address] LIKE N'%สมุทรสาคร%' THEN 'Samut Sakhon'
                                     WHEN a.[Address] LIKE N'%สระบุรี%' THEN 'Saraburi' WHEN a.[Address] LIKE N'%สระแก้ว%' THEN 'Sa Kaeo' WHEN a.[Address] LIKE N'%สิงห์บุรี%' THEN 'Sing Buri' WHEN a.[Address]
                                     LIKE N'%สุพรรณบุรี%' OR
                                    a.[Address] LIKE N'%สุพรรณ%' OR
                                    a.[Address] LIKE '%Suphan%' OR
                                    a.[Province] LIKE N'%สุพรรณบุรี%' OR
                                    a.[Province] LIKE N'%สุพรรณ%' OR
                                    a.[Province] LIKE '%Suphan%' THEN 'Suphan Buri' WHEN a.[Address] LIKE N'%อ่างทอง%' THEN 'Ang Thong' WHEN a.[Address] LIKE N'%พระนครศรีอยุธยา%' OR
                                    a.[Address] LIKE '%Ayutth%' OR
                                    a.[Address] LIKE N'%อยุธยา%' OR
                                    a.[Address] LIKE N'%พระนครศรีอยุธยา%' OR
                                    a.[Province] LIKE '%Ayutth%' OR
                                    a.[Province] LIKE N'%อยุธยา%' THEN 'Phra Nakhon Si Ayutthaya' WHEN a.[Address] IS NULL OR
                                    trim(a.[Address]) = '' OR
                                    trim(a.[Address]) = '-' THEN 'Empty' ELSE 'NA' END AS CLEAN_PROVINCE, CASE WHEN a.ClosedDate IS NOT NULL OR
                                    trim(a.BranchName) LIKE N'%ปิด%' OR
                                    trim(a.BranchName) LIKE N'%ยกเลิก%' OR
                                    trim(a.BranchName) LIKE '%close%' OR
                                    trim(a.BranchName) LIKE N'%ว่าง%' OR
                                    trim(a.BranchName) LIKE '%-%' OR
                                    trim(a.BranchType) IS NULL THEN 'InActive' ELSE 'Active' END AS BRANCH_STATUS
                  FROM      rpt.dim_branch_itec AS a) AS aa LEFT OUTER JOIN
                  ci.thailand_map AS b ON aa.CLEAN_PROVINCE = b.Province_EN

-- ci.clean_item_category_itec
create view ci.clean_item_category_itec

as

SELECT ItemId, ItemName, CategoryName, SubCategoryName, [Model/Series], Brand, IS_Promotion, IS_Demo_Product, IS_Gaming, IS_Smartphone, IS_Mobile, IS_iPhone, IS_Galaxy, 
                  IS_iPad, IS_Tablet, IS_Watch, IS_Applewatch, IS_AirPod, IS_HeadSet, IS_HeadPhone, IS_EarPhone, IS_Earcap, IS_Mouse, IS_Keyboard, IS_Software, IS_AppleCare, 
                  IS_Insurance, IS_Care, IS_Playstation, IS_NintendoSwitch, IS_Nintendo_SwitchG, IS_PC, IS_iMac, IS_Desktop, IS_Computer, IS_Notebook, IS_Macbook, IS_GraphicCard, 
                  IS_PowerSupply, IS_Mainboard, IS_RAM, IS_CPU, IS_Cooling, IS_Harddisk, IS_Camera, IS_Adapter, IS_Charger, IS_PowerBank, IS_Case, IS_Casing, IS_Protect, IS_Bumper, 
                  IS_film, IS_Monitor, IS_Printer, IS_Toner, IS_Cartridge, IS_Cable, IS_USB, IS_Speaker, IS_Gadget, IS_Accessory, IS_Sim, IS_Flashdrive, IS_SD, IS_Card, IS_Microphone, 
                  IS_Buletooth, IS_Battery, IS_Pin, IS_Strap, IS_Stand, IS_Dock, Sale_Type, Product_Dimension, Product_Purpose, Main_Product_Dimension, 
                  CASE WHEN aaa.Main_Product_Dimension = 'Smart Phone' AND (aaa.IS_Adapter = 1 OR
                  aaa.IS_Charger = 1) THEN 'Smart Phone Adapter/Charger' WHEN aaa.Main_Product_Dimension = 'Smart Phone' AND (aaa.IS_Case = 1 OR
                  aaa.IS_Casing = 1 OR
                  aaa.IS_Protect = 1 OR
                  aaa.IS_Bumper = 1) THEN 'Smart Phone Case' WHEN aaa.Main_Product_Dimension = 'Smart Phone' AND (aaa.IS_film = 1) 
                  THEN 'Smart Phone Film' WHEN aaa.Main_Product_Dimension = 'Smart Phone' AND (aaa.IS_Cable = 1) 
                  THEN 'Smart Phone Cable' WHEN aaa.Main_Product_Dimension = 'Smart Phone' AND (aaa.IS_AppleCare = 1 OR
                  aaa.IS_Insurance = 1 OR
                  aaa.IS_Care = 1) THEN 'Smart Phone Insurance' WHEN aaa.Main_Product_Dimension = 'Smart Phone' AND (aaa.IS_Pin = 1 OR
                  aaa.IS_Strap = 1 OR
                  aaa.IS_stand = 1 OR
                  aaa.IS_Dock = 1 OR
                  aaa.IS_Accessory = 1) 
                  THEN 'Smart Phone Other Accessory' WHEN aaa.Main_Product_Dimension = 'Smart Phone' THEN 'Smart Phone Main' WHEN aaa.Main_Product_Dimension = 'Tablet' AND
                   (aaa.IS_Adapter = 1 OR
                  aaa.IS_Charger = 1) THEN 'Tablet Adapter/Charger' WHEN aaa.Main_Product_Dimension = 'Tablet' AND (aaa.IS_Case = 1 OR
                  aaa.IS_Casing = 1 OR
                  aaa.IS_Protect = 1 OR
                  aaa.IS_Bumper = 1) THEN 'Tablet Case' WHEN aaa.Main_Product_Dimension = 'Tablet' AND (aaa.IS_film = 1) 
                  THEN 'Tablet Film' WHEN aaa.Main_Product_Dimension = 'Tablet' AND (aaa.IS_Cable = 1) THEN 'Tablet Cable' WHEN aaa.Main_Product_Dimension = 'Tablet' AND 
                  (aaa.IS_AppleCare = 1 OR
                  aaa.IS_Insurance = 1 OR
                  aaa.IS_Care = 1) THEN 'Tablet Insurance' WHEN aaa.Main_Product_Dimension = 'Tablet' AND (aaa.IS_Pin = 1 OR
                  aaa.IS_Strap = 1 OR
                  aaa.IS_stand = 1 OR
                  aaa.IS_Dock = 1 OR
                  aaa.IS_Accessory = 1) 
                  THEN 'Tablet Other Accessory' WHEN aaa.Main_Product_Dimension = 'Tablet' THEN 'Tablet Main' WHEN aaa.Main_Product_Dimension = 'Smart Watch' AND 
                  (aaa.IS_Adapter = 1 OR
                  aaa.IS_Charger = 1) THEN 'Smart Watch Adapter/Charger' WHEN aaa.Main_Product_Dimension = 'Smart Watch' AND (aaa.IS_Case = 1 OR
                  aaa.IS_Casing = 1 OR
                  aaa.IS_Protect = 1 OR
                  aaa.IS_Bumper = 1) THEN 'Smart Watch Case' WHEN aaa.Main_Product_Dimension = 'Smart Watch' AND (aaa.IS_film = 1) 
                  THEN 'Smart Watch Film' WHEN aaa.Main_Product_Dimension = 'Smart Watch' AND (aaa.IS_AppleCare = 1 OR
                  aaa.IS_Insurance = 1 OR
                  aaa.IS_Care = 1) THEN 'Smart Watch Insurance' WHEN aaa.Main_Product_Dimension = 'Smart Watch' AND (aaa.IS_Pin = 1 OR
                  aaa.IS_Strap = 1 OR
                  aaa.IS_stand = 1 OR
                  aaa.IS_Dock = 1 OR
                  aaa.IS_Accessory = 1) 
                  THEN 'Smart Watch Other Accessory' WHEN aaa.Main_Product_Dimension = 'Smart Watch' THEN 'Smart Watch Main' WHEN aaa.Main_Product_Dimension = 'HeadSet&Earpiece'
                   AND (aaa.IS_Adapter = 1 OR
                  aaa.IS_Charger = 1) THEN 'HeadSet&Earpiece Adapter/Charger' WHEN aaa.Main_Product_Dimension = 'HeadSet&Earpiece' AND (aaa.IS_Case = 1 OR
                  aaa.IS_Casing = 1 OR
                  aaa.IS_Protect = 1 OR
                  aaa.IS_Bumper = 1) 
                  THEN 'HeadSet&Earpiece Case' WHEN aaa.Main_Product_Dimension = 'HeadSet&Earpiece' THEN 'HeadSet&Earpiece Main' WHEN aaa.Main_Product_Dimension = 'Mouse&Keyboard'
                   AND (aaa.IS_Mouse = 1 AND aaa.IS_Keyboard = 0) THEN 'Mouse' WHEN aaa.Main_Product_Dimension = 'Mouse&Keyboard' AND (aaa.IS_Mouse = 0 AND aaa.IS_Keyboard = 1) 
                  THEN 'Keyboard' WHEN aaa.Main_Product_Dimension = 'Mouse&Keyboard' AND (aaa.IS_Mouse = 1 AND aaa.IS_Keyboard = 1) 
                  THEN 'Bundle Mouse&Keyboard' WHEN aaa.Main_Product_Dimension = 'Software' THEN 'Software' WHEN aaa.Main_Product_Dimension = 'Insurance' THEN 'Insurance' WHEN
                   aaa.Main_Product_Dimension = 'Console Gaming' THEN 'Console Gaming' WHEN aaa.Main_Product_Dimension = 'PC' THEN aaa.Product_Purpose + '-' + aaa.Main_Product_Dimension
                   WHEN aaa.Main_Product_Dimension = 'Notebook' THEN aaa.Product_Purpose + '-' + aaa.Main_Product_Dimension WHEN aaa.Main_Product_Dimension = 'PC&Notebook Component'
                   AND aaa.IS_GraphicCard = 1 THEN 'GraphicCard' WHEN aaa.Main_Product_Dimension = 'PC&Notebook Component' AND 
                  aaa.IS_PowerSupply = 1 THEN 'PowerSupply' WHEN aaa.Main_Product_Dimension = 'PC&Notebook Component' AND 
                  aaa.IS_Mainboard = 1 THEN 'Mainboard' WHEN aaa.Main_Product_Dimension = 'PC&Notebook Component' AND 
                  aaa.IS_RAM = 1 THEN 'RAM' WHEN aaa.Main_Product_Dimension = 'PC&Notebook Component' AND 
                  aaa.IS_CPU = 1 THEN 'CPU' WHEN aaa.Main_Product_Dimension = 'PC&Notebook Component' AND 
                  aaa.IS_Cooling = 1 THEN 'Cooling System' ELSE aaa.Main_Product_Dimension END AS Sub_Product_Dimension
FROM     (SELECT ItemId, ItemName, CategoryName, SubCategoryName, [Model/Series], Brand, IS_Promotion, IS_Demo_Product, IS_Gaming, IS_Smartphone, IS_Mobile, IS_iPhone, 
                                    IS_Galaxy, IS_iPad, IS_Tablet, IS_Watch, IS_Applewatch, IS_AirPod, IS_HeadSet, IS_HeadPhone, IS_EarPhone, IS_Earcap, IS_Mouse, IS_Keyboard, IS_Software, 
                                    IS_AppleCare, IS_Insurance, IS_Care, IS_Playstation, IS_NintendoSwitch, IS_Nintendo_SwitchG, IS_PC, IS_iMac, IS_Desktop, IS_Computer, IS_Notebook, 
                                    IS_Macbook, IS_GraphicCard, IS_PowerSupply, IS_Mainboard, IS_RAM, IS_CPU, IS_Cooling, IS_Harddisk, IS_Camera, IS_Adapter, IS_Charger, IS_PowerBank, 
                                    IS_Case, IS_Casing, IS_Protect, IS_Bumper, IS_film, IS_Monitor, IS_Printer, IS_Toner, IS_Cartridge, IS_Cable, IS_USB, IS_Speaker, IS_Gadget, IS_Accessory, IS_Sim, 
                                    IS_Flashdrive, IS_SD, IS_Card, IS_Microphone, IS_Buletooth, IS_Battery, IS_Pin, IS_Strap, IS_Stand, IS_Dock, 
                                    CASE WHEN aa.IS_Promotion = 1 THEN 'Promotion Sale' ELSE 'Normal Sale' END AS Sale_Type, 
                                    CASE WHEN aa.IS_Demo_Product = 1 THEN 'Demo Product' ELSE 'Normal Product' END AS Product_Dimension, 
                                    CASE WHEN aa.IS_Gaming = 1 THEN 'Gaming' ELSE 'Ordinary' END AS Product_Purpose, CASE WHEN aa.IS_Smartphone = 1 OR
                                    aa.IS_Mobile = 1 OR
                                    aa.IS_Galaxy = 1 OR
                                    aa.IS_iPhone = 1 THEN 'Smart Phone' WHEN aa.IS_iPad = 1 OR
                                    aa.IS_Tablet = 1 THEN 'Tablet' WHEN aa.IS_Watch = 1 THEN 'Smart Watch' WHEN aa.IS_AirPod = 1 OR
                                    aa.IS_HeadSet = 1 OR
                                    aa.IS_HeadPhone = 1 THEN 'HeadSet&Earpiece' WHEN aa.IS_Mouse = 1 OR
                                    IS_Keyboard = 1 THEN 'Mouse&Keyboard' WHEN aa.IS_Software = 1 THEN 'Software' WHEN aa.IS_AppleCare = 1 OR
                                    aa.IS_Insurance = 1 OR
                                    aa.IS_Care = 1 THEN 'Insurance' WHEN aa.IS_Nintendo_SwitchG = 1 OR
                                    aa.IS_NintendoSwitch = 1 OR
                                    aa.IS_Playstation = 1 THEN 'Console Gaming' WHEN (aa.IS_iMac = 1 OR
                                    aa.IS_PC = 1 OR
                                    aa.IS_Desktop = 1 OR
                                    aa.is_computer = 1) AND (aa.IS_Notebook = 0 OR
                                    aa.IS_macbook = 0) THEN 'PC' WHEN (aa.IS_iMac = 0 OR
                                    aa.IS_PC = 0 OR
                                    aa.IS_Desktop = 0 OR
                                    aa.is_computer = 0) AND (aa.IS_Notebook = 1 OR
                                    aa.IS_macbook = 1) THEN 'Notebook' WHEN aa.IS_GraphicCard = 1 OR
                                    aa.IS_PowerSupply = 1 OR
                                    aa.IS_Mainboard = 1 OR
                                    aa.IS_RAM = 1 OR
                                    aa.IS_CPU = 1 OR
                                    aa.IS_Cooling = 1 OR
                                    aa.IS_Harddisk = 1 THEN 'PC&Notebook Component' WHEN aa.IS_Camera = 1 THEN 'Camera' WHEN aa.IS_Adapter = 1 OR
                                    aa.IS_Charger = 1 OR
                                    aa.IS_PowerBank = 1 THEN 'Adapter/Charger/Powerbank' ELSE 'Accessory and Others' END AS Main_Product_Dimension
                  FROM      (SELECT ItemId, ItemName, CategoryName, SubCategoryName, [Model/Series], Brand, CASE WHEN a.ItemName LIKE '%promo%' OR
                                                       a.CategoryName LIKE '%promo%' OR
                                                       a.SubCategoryName LIKE '%promo%' THEN 1 ELSE 0 END AS IS_Promotion, CASE WHEN a.ItemName LIKE '%demo%' OR
                                                       a.CategoryName LIKE '%demo%' OR
                                                       a.SubCategoryName LIKE '%demo%' THEN 1 ELSE 0 END AS IS_Demo_Product, CASE WHEN a.ItemName LIKE '%gaming%' OR
                                                       a.CategoryName LIKE '%gaming%' OR
                                                       a.SubCategoryName LIKE '%gaming%' THEN 1 ELSE 0 END AS IS_Gaming, CASE WHEN a.ItemName LIKE '%smartphone%' OR
                                                       a.CategoryName LIKE '%smartphone%' OR
                                                       a.SubCategoryName LIKE '%smartphone%' THEN 1 ELSE 0 END AS IS_Smartphone, CASE WHEN a.ItemName LIKE '%mobile%' OR
                                                       a.CategoryName LIKE '%mobile%' OR
                                                       a.SubCategoryName LIKE '%mobile%' THEN 1 ELSE 0 END AS IS_Mobile, CASE WHEN a.ItemName LIKE '%iphone%' OR
                                                       a.CategoryName LIKE '%iphone%' OR
                                                       a.SubCategoryName LIKE '%iphone%' THEN 1 ELSE 0 END AS IS_iPhone, CASE WHEN a.ItemName LIKE '%galaxy%' OR
                                                       a.CategoryName LIKE '%galaxy%' OR
                                                       a.SubCategoryName LIKE '%galaxy%' THEN 1 ELSE 0 END AS IS_Galaxy, CASE WHEN a.ItemName LIKE '%ipad%' OR
                                                       a.CategoryName LIKE '%ipad%' OR
                                                       a.SubCategoryName LIKE '%ipad%' THEN 1 ELSE 0 END AS IS_iPad, CASE WHEN a.ItemName LIKE '%tablet%' OR
                                                       a.CategoryName LIKE '%tablet%' OR
                                                       a.SubCategoryName LIKE '%tablet%' THEN 1 ELSE 0 END AS IS_Tablet, CASE WHEN a.ItemName LIKE '%watch%' OR
                                                       a.CategoryName LIKE '%watch%' OR
                                                       a.SubCategoryName LIKE '%watch%' THEN 1 ELSE 0 END AS IS_Watch, CASE WHEN a.ItemName LIKE '%apple watch%' OR
                                                       a.CategoryName LIKE '%apple watch%' OR
                                                       a.SubCategoryName LIKE '%apple watch%' OR
                                                       a.ItemName LIKE '%applewatch%' OR
                                                       a.CategoryName LIKE '%applewatch%' OR
                                                       a.SubCategoryName LIKE '%applewatch%' THEN 1 ELSE 0 END AS IS_Applewatch, CASE WHEN a.ItemName LIKE '%airpod%' OR
                                                       a.CategoryName LIKE '%airpod%' OR
                                                       a.SubCategoryName LIKE '%airpod%' THEN 1 ELSE 0 END AS IS_AirPod, CASE WHEN a.ItemName LIKE '%headset%' OR
                                                       a.CategoryName LIKE '%headset%' OR
                                                       a.SubCategoryName LIKE '%headset%' THEN 1 ELSE 0 END AS IS_HeadSet, CASE WHEN a.ItemName LIKE '%headphone%' OR
                                                       a.CategoryName LIKE '%headphone%' OR
                                                       a.SubCategoryName LIKE '%headphone%' OR
                                                       a.ItemName LIKE '%head phone%' OR
                                                       a.CategoryName LIKE '%head phone%' OR
                                                       a.SubCategoryName LIKE '%head phone%' THEN 1 ELSE 0 END AS IS_HeadPhone, CASE WHEN a.ItemName LIKE '%earphon%' OR
                                                       a.CategoryName LIKE '%earphon%' OR
                                                       a.SubCategoryName LIKE '%earphon%' THEN 1 ELSE 0 END AS IS_EarPhone, CASE WHEN a.ItemName LIKE '%earcap%' OR
                                                       a.CategoryName LIKE '%earcap%' OR
                                                       a.SubCategoryName LIKE '%earcap%' THEN 1 ELSE 0 END AS IS_Earcap, CASE WHEN a.ItemName LIKE '%mouse%' OR
                                                       a.CategoryName LIKE '%mouse%' OR
                                                       a.SubCategoryName LIKE '%mouse%' THEN 1 ELSE 0 END AS IS_Mouse, CASE WHEN a.ItemName LIKE '%keyboard%' OR
                                                       a.CategoryName LIKE '%keyboard%' OR
                                                       a.SubCategoryName LIKE '%keyboard%' THEN 1 ELSE 0 END AS IS_Keyboard, CASE WHEN a.ItemName LIKE '%software%' OR
                                                       a.CategoryName LIKE '%software%' OR
                                                       a.SubCategoryName LIKE '%software%' THEN 1 ELSE 0 END AS IS_Software, CASE WHEN a.ItemName LIKE '%apple care%' OR
                                                       a.CategoryName LIKE '%apple care%' OR
                                                       a.SubCategoryName LIKE '%apple care%' THEN 1 ELSE 0 END AS IS_AppleCare, CASE WHEN a.ItemName LIKE '%insurance%' OR
                                                       a.CategoryName LIKE '%insurance%' OR
                                                       a.SubCategoryName LIKE '%insurance%' THEN 1 ELSE 0 END AS IS_Insurance, CASE WHEN a.ItemName LIKE '%care%' OR
                                                       a.CategoryName LIKE '%care%' OR
                                                       a.SubCategoryName LIKE '%care%' THEN 1 ELSE 0 END AS IS_Care, CASE WHEN a.ItemName LIKE '%playstation%' OR
                                                       a.CategoryName LIKE '%playstation%' OR
                                                       a.SubCategoryName LIKE '%playstation%' THEN 1 ELSE 0 END AS IS_Playstation, CASE WHEN a.ItemName LIKE '%nintendo switch%' OR
                                                       a.CategoryName LIKE '%nintendo switch%' OR
                                                       a.SubCategoryName LIKE '%nintendo switch%' THEN 1 ELSE 0 END AS IS_NintendoSwitch, CASE WHEN a.ItemName LIKE '%switch-g%' OR
                                                       a.CategoryName LIKE '%switch-g%' OR
                                                       a.SubCategoryName LIKE '%switch-g%' THEN 1 ELSE 0 END AS IS_Nintendo_SwitchG, CASE WHEN a.ItemName LIKE '%pc%' OR
                                                       a.CategoryName LIKE '%pc%' OR
                                                       a.SubCategoryName LIKE '%pc%' THEN 1 ELSE 0 END AS IS_PC, CASE WHEN a.ItemName LIKE '%imac%' OR
                                                       a.CategoryName LIKE '%imac%' OR
                                                       a.SubCategoryName LIKE '%imac%' THEN 1 ELSE 0 END AS IS_iMac, CASE WHEN a.ItemName LIKE '%desktop%' OR
                                                       a.CategoryName LIKE '%desktop%' OR
                                                       a.SubCategoryName LIKE '%desktop%' THEN 1 ELSE 0 END AS IS_Desktop, CASE WHEN a.ItemName LIKE '%computer%' OR
                                                       a.CategoryName LIKE '%computer%' OR
                                                       a.SubCategoryName LIKE '%computer%' THEN 1 ELSE 0 END AS IS_Computer, CASE WHEN a.ItemName LIKE '%notebook%' OR
                                                       a.CategoryName LIKE '%notebook%' OR
                                                       a.SubCategoryName LIKE '%notebook%' THEN 1 ELSE 0 END AS IS_Notebook, CASE WHEN a.ItemName LIKE '%macbook%' OR
                                                       a.CategoryName LIKE '%macbook%' OR
                                                       a.SubCategoryName LIKE '%macbook%' THEN 1 ELSE 0 END AS IS_Macbook, CASE WHEN a.ItemName LIKE '%graphic card%' OR
                                                       a.CategoryName LIKE '%graphic card%' OR
                                                       a.SubCategoryName LIKE '%graphic card%' THEN 1 ELSE 0 END AS IS_GraphicCard, CASE WHEN a.ItemName LIKE '%power supply%' OR
                                                       a.CategoryName LIKE '%power supply%' OR
                                                       a.SubCategoryName LIKE '%power supply%' THEN 1 ELSE 0 END AS IS_PowerSupply, CASE WHEN a.ItemName LIKE '%mainboard%' OR
                                                       a.CategoryName LIKE '%mainboard%' OR
                                                       a.SubCategoryName LIKE '%mainboard%' THEN 1 ELSE 0 END AS IS_Mainboard, CASE WHEN a.ItemName LIKE '%ram%' OR
                                                       a.CategoryName LIKE '%ram%' OR
                                                       a.SubCategoryName LIKE '%ram%' THEN 1 ELSE 0 END AS IS_RAM, CASE WHEN a.ItemName LIKE '%cpu%' OR
                                                       a.CategoryName LIKE '%cpu%' OR
                                                       a.SubCategoryName LIKE '%cpu%' THEN 1 ELSE 0 END AS IS_CPU, CASE WHEN a.ItemName LIKE '%cooling%' OR
                                                       a.CategoryName LIKE '%cooling%' OR
                                                       a.SubCategoryName LIKE '%cooling%' THEN 1 ELSE 0 END AS IS_Cooling, CASE WHEN (a.CategoryName LIKE '%internal harddrive%' OR
                                                       a.SubCategoryName LIKE '%internal harddrive%' OR
                                                       a.ItemName LIKE '%internal harddrive%' OR
                                                       a.CategoryName LIKE '%Solid State Drive%' OR
                                                       a.SubCategoryName LIKE '%Solid State Drive%' OR
                                                       a.ItemName LIKE '%Solid State Drive%' OR
                                                       a.CategoryName LIKE '%ssd%' OR
                                                       a.SubCategoryName LIKE '%ssd%' OR
                                                       a.ItemName LIKE '%ssd%' OR
                                                       a.CategoryName LIKE '%hdd%' OR
                                                       a.SubCategoryName LIKE '%hdd%' OR
                                                       a.ItemName LIKE '%hdd%' OR
                                                       a.CategoryName LIKE '%h/d%' OR
                                                       a.SubCategoryName LIKE '%h/d%' OR
                                                       a.ItemName LIKE '%h/d%') AND (a.CategoryName NOT LIKE '%portable%' OR
                                                       a.SubCategoryName NOT LIKE '%portable%' OR
                                                       a.ItemName NOT LIKE '%portable%' OR
                                                       a.CategoryName NOT LIKE '%external%' OR
                                                       a.SubCategoryName NOT LIKE '%external%' OR
                                                       a.ItemName NOT LIKE '%external%') THEN 1 ELSE 0 END AS IS_Harddisk, CASE WHEN a.ItemName LIKE '%camera%' OR
                                                       a.CategoryName LIKE '%camera%' OR
                                                       a.SubCategoryName LIKE '%camera%' THEN 1 ELSE 0 END AS IS_Camera, CASE WHEN a.ItemName LIKE '%adapter%' OR
                                                       a.CategoryName LIKE '%adapter%' OR
                                                       a.SubCategoryName LIKE '%adapter%' THEN 1 ELSE 0 END AS IS_Adapter, CASE WHEN a.ItemName LIKE '%charger%' OR
                                                       a.CategoryName LIKE '%charger%' OR
                                                       a.SubCategoryName LIKE '%charger%' THEN 1 ELSE 0 END AS IS_Charger, CASE WHEN a.ItemName LIKE '%power bank%' OR
                                                       a.CategoryName LIKE '%power bank%' OR
                                                       a.SubCategoryName LIKE '%powerbank%' OR
                                                       a.ItemName LIKE '%powerbank%' OR
                                                       a.CategoryName LIKE '%powerbank%' OR
                                                       a.SubCategoryName LIKE '%powerbank%' THEN 1 ELSE 0 END AS IS_PowerBank, CASE WHEN a.ItemName LIKE '%case%' OR
                                                       a.CategoryName LIKE '%case%' OR
                                                       a.SubCategoryName LIKE '%case%' THEN 1 ELSE 0 END AS IS_Case, CASE WHEN a.ItemName LIKE '%casing%' OR
                                                       a.CategoryName LIKE '%casing%' OR
                                                       a.SubCategoryName LIKE '%casing%' THEN 1 ELSE 0 END AS IS_Casing, CASE WHEN a.ItemName LIKE '%protec%' OR
                                                       a.CategoryName LIKE '%protec%' OR
                                                       a.SubCategoryName LIKE '%protec%' THEN 1 ELSE 0 END AS IS_Protect, CASE WHEN a.ItemName LIKE '%bumper%' OR
                                                       a.CategoryName LIKE '%bumper%' OR
                                                       a.SubCategoryName LIKE '%bumper%' THEN 1 ELSE 0 END AS IS_Bumper, CASE WHEN a.ItemName LIKE '%film%' OR
                                                       a.CategoryName LIKE '%film%' OR
                                                       a.SubCategoryName LIKE '%film%' THEN 1 ELSE 0 END AS IS_film, CASE WHEN a.ItemName LIKE '%monitor%' OR
                                                       a.CategoryName LIKE '%monitor%' OR
                                                       a.SubCategoryName LIKE '%monitor%' THEN 1 ELSE 0 END AS IS_Monitor, CASE WHEN a.ItemName LIKE '%printer%' OR
                                                       a.CategoryName LIKE '%printer%' OR
                                                       a.SubCategoryName LIKE '%printer%' THEN 1 ELSE 0 END AS IS_Printer, CASE WHEN a.ItemName LIKE '%toner%' OR
                                                       a.CategoryName LIKE '%toner%' OR
                                                       a.SubCategoryName LIKE '%toner%' THEN 1 ELSE 0 END AS IS_Toner, CASE WHEN a.ItemName LIKE '%cartridge%' OR
                                                       a.CategoryName LIKE '%cartridge%' OR
                                                       a.SubCategoryName LIKE '%cartridge%' THEN 1 ELSE 0 END AS IS_Cartridge, CASE WHEN a.ItemName LIKE '%cable%' OR
                                                       a.CategoryName LIKE '%cable%' OR
                                                       a.SubCategoryName LIKE '%cable%' THEN 1 ELSE 0 END AS IS_Cable, CASE WHEN a.ItemName LIKE '%usb%' OR
                                                       a.CategoryName LIKE '%usb%' OR
                                                       a.SubCategoryName LIKE '%usb%' THEN 1 ELSE 0 END AS IS_USB, CASE WHEN a.ItemName LIKE '%speaker%' OR
                                                       a.CategoryName LIKE '%speaker%' OR
                                                       a.SubCategoryName LIKE '%speaker%' THEN 1 ELSE 0 END AS IS_Speaker, CASE WHEN a.ItemName LIKE '%gadget%' OR
                                                       a.CategoryName LIKE '%gadget%' OR
                                                       a.SubCategoryName LIKE '%gadget%' THEN 1 ELSE 0 END AS IS_Gadget, CASE WHEN a.ItemName LIKE '%accesso%' OR
                                                       a.CategoryName LIKE '%accesso%' OR
                                                       a.SubCategoryName LIKE '%accesso%' THEN 1 ELSE 0 END AS IS_Accessory, CASE WHEN a.ItemName LIKE '%sim%' OR
                                                       a.CategoryName LIKE '%sim%' OR
                                                       a.SubCategoryName LIKE '%sim%' THEN 1 ELSE 0 END AS IS_Sim, CASE WHEN a.ItemName LIKE '%flash drive%' OR
                                                       a.CategoryName LIKE '%flash drive%' OR
                                                       a.SubCategoryName LIKE '%flash drive%' THEN 1 ELSE 0 END AS IS_Flashdrive, CASE WHEN a.ItemName LIKE '%sd%' OR
                                                       a.CategoryName LIKE '%sd%' OR
                                                       a.SubCategoryName LIKE '%sd%' THEN 1 ELSE 0 END AS IS_SD, CASE WHEN a.ItemName LIKE '%card%' OR
                                                       a.CategoryName LIKE '%card%' OR
                                                       a.SubCategoryName LIKE '%card%' THEN 1 ELSE 0 END AS IS_Card, CASE WHEN a.ItemName LIKE '%microphone%' OR
                                                       a.CategoryName LIKE '%microphone%' OR
                                                       a.SubCategoryName LIKE '%microphone%' THEN 1 ELSE 0 END AS IS_Microphone, CASE WHEN a.ItemName LIKE '%bluetooth%' OR
                                                       a.CategoryName LIKE '%bluetooth%' OR
                                                       a.SubCategoryName LIKE '%bluetooth%' THEN 1 ELSE 0 END AS IS_Buletooth, CASE WHEN a.ItemName LIKE '%battery%' OR
                                                       a.CategoryName LIKE '%battery%' OR
                                                       a.SubCategoryName LIKE '%battery%' THEN 1 ELSE 0 END AS IS_Battery, CASE WHEN a.ItemName LIKE '%pin%' OR
                                                       a.CategoryName LIKE '%pin%' OR
                                                       a.SubCategoryName LIKE '%pin%' THEN 1 ELSE 0 END AS IS_Pin, CASE WHEN a.ItemName LIKE '%strap%' OR
                                                       a.CategoryName LIKE '%strap%' OR
                                                       a.SubCategoryName LIKE '%strap%' THEN 1 ELSE 0 END AS IS_Strap, CASE WHEN a.ItemName LIKE '%stand%' OR
                                                       a.CategoryName LIKE '%stand%' OR
                                                       a.SubCategoryName LIKE '%stand%' THEN 1 ELSE 0 END AS IS_Stand, CASE WHEN a.ItemName LIKE '%dock%' OR
                                                       a.CategoryName LIKE '%dock%' OR
                                                       a.SubCategoryName LIKE '%dock%' THEN 1 ELSE 0 END AS IS_Dock
                                     FROM      rpt.dim_item_itec AS a) AS aa) AS aaa


-- ci.monthly_item_sale_itec
-----------------------------------------------------------Monthly_Sale_Transaction----------------------------------------------------------------
create view ci.monthly_item_sale_itec

as

select  

        cast(BASE.End_Month_Date as date) as END_MONTH_DATE
        ,cast(base.Sale_Month_Year as varchar(7)) as SALE_MONTH_YEAR
        ,cast(base.BRANCH_ID as int) as BRANCH_ID
        ,cast(base.PRODUCT_ID as varchar(40)) as PRODUCT_ID
        ,cast(isnull(base.NO_OF_UNIT,0) as int) as NO_OF_SALE_UNIT
        ,cast(isnull(base.PRODUCT_COST_AMT,0) as float) as PRODUCT_COST_AMT
        ,cast(isnull (base.PRODUCT_SALE_AMT,0) as float) as PRODUCT_SALE_AMT
        ,cast(base.SHELF_LIFE_DAY as int) as SHELF_LIFE_DAY

from
(select  
        aa.END_MONTH_DATE
        ,aa.SALE_MONTH_YEAR
        ,aa.SalesBranch as BRANCH_ID
        ,aa.ItemId as PRODUCT_ID
        ,datediff(day, min(aa.Sale_Date),max(aa.Sale_Date)) as SHELF_LIFE_DAY
        ,sum(aa.SalesQty) as NO_OF_UNIT
        ,sum(aa.CostAmount) as PRODUCT_COST_AMT
        ,sum(aa.SalesAmount) as PRODUCT_SALE_AMT
from
      
        (SELECT  
            a.SalesCrDatetime
            ,cast(a.SalesCrDatetime as date) as Sale_Date
            ,eomonth(cast(a.SalesCrDatetime as date)) as End_Month_Date
            ,(cast(month(cast(a.SalesCrDatetime as date)) as varchar(2))+'-'+cast(year(cast(a.SalesCrDatetime as date)) as varchar(4))) as Sale_Month_Year
            ,a.SalesBranch
            ,a.ItemId
            ,a.SalesQty
            ,a.CostAmount
            ,a.SalesAmount
            FROM [_db1_3f9c2a7e-8b41-4d6f-9c25-1a7e5c0d2b8f].[rpt].[fact_sales_itec] a) as aa
group by 
        aa.End_Month_Date
        ,aa.Sale_Month_Year
        ,aa.SalesBranch
        ,aa.ItemId) BASE


-- ci.integrated_sale_and_inventory
------------------------------------------------------------------Sale_and_inventory------------------------------------------------------------------------------

create view ci.integrated_sale_and_inventory 

as 

--18,070,548
--19,469,566

select	cast(aa.AS_OF_DATE as date) as AS_OF_DATE 
		,cast(aa.STOCK_MONTH_YEAR as varchar) as STOCK_MONTH_YEAR
		,cast(aa.SALE_MONTH_YEAR as varchar) as SALE_MONTH_YEAR
		,cast(aa.END_MONTH_DATE as date) as END_MONTH_DATE
		,cast(aa.MAIN_AS_OF_DATE as date) as MAIN_AS_OF_DATE
		,cast(aa.BRANCH_ID_STOCK as int) as BRANCH_ID_STOCK
		,cast(aa.BRANCH_ID_SALE as int) as BRANCH_ID_SALE
		,cast(aa.BRANCH_ID_MAIN as int) as BRANCH_ID_MAIN
		,cast(aa.PRODUCT_ID_STOCK as varchar) as PRODUCT_ID_STOCK
		,cast(aa.PRODUCT_ID_SALE as varchar) as PRODUCT_ID_SALE
		,cast(aa.PRODUCT_ID_MAIN as varchar) as PRODUCT_ID_MAIN
		,cast(aa.NO_OF_INVENTORY_UNIT as int) as NO_OF_INVENTORY_UNIT
		,cast(aa.NO_OF_SALE_UNIT as int) as NO_OF_SALE_UNIT
		,cast(aa.PRODUCT_COST_AMT as float) as PRODUCT_COST_AMT
		,cast(aa.PRODUCT_SALE_AMT as float) as PRODUCT_SALE_AMT
		,cast(aa.SHELF_LIFE_DAY as int) as SHELF_LIFE_DAY
		,cast(bb.CategoryName as varchar) as category_itec
		,cast(bb.SubCategoryName as varchar) as Subcategory_itec
		,cast(bb.ItemName as varchar) as ItemName
		,cast(bb.Brand as varchar) as Brand
		,cast(bb.Sale_Type as varchar) as Sale_Type
		,cast(bb.Product_Dimension as varchar) as Product_Dimension
		,cast(bb.Main_Product_Dimension as varchar) as Main_Product_Dimension
		,cast(bb.Sub_Product_Dimension as varchar) as Sub_Product_Dimension
		,cast(bb.Product_Purpose as varchar) as Product_Purpose
from
(select	a.AS_OF_DATE,a.STOCK_MONTH_YEAR,b.SALE_MONTH_YEAR,b.END_MONTH_DATE
		,eomonth(isnull(a.AS_OF_DATE, b.END_MONTH_DATE)) as MAIN_AS_OF_DATE
		,a.BRANCH_ID as BRANCH_ID_STOCK
		,b.BRANCH_ID as BRANCH_ID_SALE
		,isnull(a.BRANCH_ID, b.BRANCH_ID) as BRANCH_ID_MAIN
		,a.PRODUCT_ID as PRODUCT_ID_STOCK
		,b.PRODUCT_ID as PRODUCT_ID_SALE
		,isnull(a.PRODUCT_ID, b.PRODUCT_ID) as PRODUCT_ID_MAIN
		,a.NO_OF_INVENTORY_UNIT
		,b.NO_OF_SALE_UNIT
		,b.PRODUCT_COST_AMT
		,b.PRODUCT_SALE_AMT
		,b.SHELF_LIFE_DAY
from ci.monthly_item_inventory_itec a
full outer join ci.monthly_item_sale_itec b
on	a.STOCK_MONTH_YEAR = b.SALE_MONTH_YEAR 
	and a.BRANCH_ID = b.BRANCH_ID 
	and a.PRODUCT_ID = b.PRODUCT_ID) aa
left join ci.clean_item_category_itec bb on aa.PRODUCT_ID_MAIN = bb.ItemId

-- ci.trn_category_ITEC
create view ci.trn_category_ITEC

as

SELECT DISTINCT 
                  a.TYPE, CASE WHEN a.[TYPE] LIKE '%QR%' THEN 'QR Code' WHEN a.[TYPE] LIKE '%pay next%' OR
                  a.[TYPE] LIKE '%SG%' OR
                  a.[TYPE] LIKE '%Samsung%' THEN 'Personal Loan' WHEN a.[TYPE] LIKE '%ali%' OR
                  a.[TYPE] LIKE '%Line%' OR
                  a.[TYPE] LIKE '%Wechat%' OR
                  a.[TYPE] LIKE '%Shopee%' OR
                  a.[TYPE] LIKE '%Robin%' THEN 'Payment Gateway' WHEN a.[TYPE] LIKE '%รูด%' OR
                  a.[TYPE] LIKE '%First Choice%' OR
                  a.[TYPE] LIKE '%ผ่อน%' OR
                  a.[TYPE] LIKE '%บัตรเครดิต%' THEN 'Credit Card' ELSE 'Unknown' END AS PAYMENT_TYPE, 
                  CASE WHEN a.[TYPE] LIKE '%ผ่อน%' THEN 'Installment' ELSE 'Full Payment' END AS INSTALLMENT_TYPE, 
                  CASE WHEN a.[TYPE] LIKE '%ktc%' THEN 'KTC' WHEN a.[TYPE] LIKE '%TTB%' THEN 'TTB' WHEN a.[TYPE] LIKE '%SCB%' THEN 'SCB' WHEN a.[TYPE] LIKE '%AMEX%'
                   THEN 'AMEX' WHEN a.[TYPE] LIKE '%Line%' THEN 'Line' WHEN a.[TYPE] LIKE '%bay%' OR
                  a.[TYPE] LIKE '%first choice%' THEN 'BAY' WHEN a.[TYPE] LIKE '%BBL%' THEN 'BBL' WHEN a.[TYPE] LIKE '%kbank%' THEN 'KBANK' WHEN a.[TYPE] LIKE '%shopee%'
                   THEN 'SHOPEE' WHEN a.[TYPE] LIKE '%citi%' THEN 'CITIBANK' WHEN a.[TYPE] LIKE '%aeon%' THEN 'AEON' WHEN a.[TYPE] LIKE '%UOB%' THEN 'UOB' WHEN a.[TYPE]
                   LIKE '%SG%' THEN 'SG Finance' WHEN a.[TYPE] LIKE '%robin%' THEN 'ROBINHOOD' WHEN a.[TYPE] LIKE '%pay next%' THEN 'ASEND' WHEN a.[TYPE] LIKE '%samsung%'
                   THEN 'Samsung Finance' ELSE 'Unknown' END AS BANK_NAME
FROM     rpt.fact_bank_itec AS a

-- ci.trn_category_BANK
---------------------------------------------------trn_category_bank---------------------------------------------------------------------------------------------------------------------
create view ci.trn_category_BANK

as

SELECT DISTINCT 
                  [TYPE], 
                  CASE WHEN a.[TYPE] LIKE '%QR%' THEN 'QR Code' WHEN a.[TYPE] LIKE '%pay next%' OR
                  a.[TYPE] LIKE '%SG%' OR
                  a.[TYPE] LIKE '%Samsung%' THEN 'Personal Loan' WHEN a.[TYPE] LIKE '%ali%' OR
                  a.[TYPE] LIKE '%Line%' OR
                  a.[TYPE] LIKE '%Wechat%' OR
                  a.[TYPE] LIKE '%Shopee%' OR
                  a.[TYPE] LIKE '%Robin%' THEN 'Payment Gateway' WHEN a.[TYPE] LIKE '%รูด%' OR
                  a.[TYPE] LIKE '%First Choice%' OR
                  a.[TYPE] LIKE '%ผ่อน%' OR
                  a.[TYPE] LIKE '%บัตรเครดิต%' OR
                  a.[TYPE] LIKE '%kbank%' OR
                  a.[TYPE] LIKE '%bay%' OR
                  a.[TYPE] LIKE '%ktc%' OR
                  a.[TYPE] LIKE '%amex%' OR
                  a.[TYPE] LIKE '%aeon%' OR
                  a.[TYPE] LIKE '%bbl%' OR
                  a.[TYPE] LIKE '%scb%' OR
                  a.[TYPE] LIKE '%scb%' OR
                  a.[TYPE] LIKE '%ttb%' OR
                  a.[TYPE] LIKE '%uob%' OR
                  a.[TYPE] LIKE '%cardx%' OR
                  a.[TYPE] LIKE '%ktb%' THEN 'Credit Card' ELSE 'Unknown' END AS PAYMENT_TYPE
                  ,CASE WHEN a.[TYPE] LIKE '%install%' THEN 'Installment' ELSE 'Full Payment' END AS INSTALLMENT_TYPE, 
                  CASE WHEN a.[TYPE] LIKE '%ktc%' THEN 'KTC' WHEN a.[TYPE] LIKE '%TTB%' THEN 'TTB' WHEN a.[TYPE] LIKE '%SCB%' OR
                  a.[TYPE] LIKE '%cardx%' THEN 'SCB' WHEN a.[TYPE] LIKE '%AMEX%' THEN 'AMEX' WHEN a.[TYPE] LIKE '%Line%' THEN 'Line' WHEN a.[TYPE] LIKE '%bay%' OR
                  a.[TYPE] LIKE '%first choice%' THEN 'BAY' WHEN a.[TYPE] LIKE '%BBL%' THEN 'BBL' WHEN a.[TYPE] LIKE '%kbank%' THEN 'KBANK' WHEN a.[TYPE] LIKE '%shopee%' THEN 'SHOPEE'
                   WHEN a.[TYPE] LIKE '%citi%' THEN 'CITIBANK' WHEN a.[TYPE] LIKE '%aeon%' THEN 'AEON' WHEN a.[TYPE] LIKE '%UOB%' THEN 'UOB' WHEN a.[TYPE] LIKE '%SG%' THEN 'SG Finance'
                   WHEN a.[TYPE] LIKE '%robin%' THEN 'ROBINHOOD' WHEN a.[TYPE] LIKE '%pay next%' THEN 'ASEND' WHEN a.[TYPE] LIKE '%samsung%' THEN 'Samsung Finance' WHEN a.[TYPE]
                   LIKE '%ktb%' THEN 'KTB' ELSE 'Unknown' END AS BANK_NAME
FROM     rpt.raw_bank_trans AS a


-- ci.npi_iphone
create view ci.npi_iphone 

as

select	main.*
		,cast(main.booking_datetime as date) as clean_bookdate
		,cast(main.finish_datetime as date) as clean_finishdate
		,main.clean_iPhone_model+'-'+main.clean_iPhone_submodel as clean_product_name1
		,main.clean_iPhone_model+'-'+main.clean_iPhone_submodel+'-'+main.device_memory as clean_product_name2
		,br1.Province_EN as book_province
		,br1.SHOP_BRAND as book_shop_brand
		,br1.Region_EN as book_region_en
		,br1.CleanBranchName as book_cleanbranchname
		,cast(main.booking_branch as nvarchar)+'-'+br1.CleanBranchName as full_book_branchname

		,br2.Province_EN as finish_province
		,br2.SHOP_BRAND as finish_shop_brand
		,br2.Region_EN as finish_region_en
		,br2.CleanBranchName as finish_cleanbranchname
		,cast(main.FinishSalesBranch as nvarchar)+'-'+br2.CleanBranchName as full_finish_branchname
from
(select	cast(a.booking_id as nvarchar)+'-'+cast(a.booking_branch as nvarchar)+'-'+cast(a.[product] as nvarchar) as unique_key
		,case	when a.booking_amount >= a.srp then 'Full' else 'Partial' end as installment_type

		,case	when a.[Model] like '%15%' then 'iPhone'+'-'+'15'
				when a.[Model] like '%16%' then 'iPhone'+'-'+'16'
				when a.[Model] like '%17%' then 'iPhone'+'-'+'17'
				when a.[Model] like '%18%' then 'iPhone'+'-'+'18'
		else 'iPhone'+'-' end as clean_iPhone_model

		,case	when a.[Model] like '%pro max%' then 'Pro Max'
				when a.[Model] like '%pro%' then 'Pro'
				when a.[Model] like '%plus%' then 'Plus'
				when a.[Model] like '%17e%' then 'e'
				when a.[Model] like '%air%' then 'Air'
				when a.[Model] like '%16e%' then 'e'
				when a.[Model] like '%duo%' then 'Duo'
		else 'Standard' end as clean_iPhone_submodel

		,case	when a.product_name like '%2tb%' then '2TB'
				when a.product_name like '%1tb%' then '1TB'
				when a.product_name like '%512gb%' then '512GB'
				when a.product_name like '%256gb%' then '256GB'
				when a.product_name like '%128gb%' then '128GB'
				when a.product_name like '%64gb%' then '64GB'
		else 'NA' end as device_memory
		,case	when a.[Model] like '%18%' and a.product_name like '%black%' then 'Black'
				when a.[Model] like '%18%' and a.product_name like '%silver%' then 'Silver'
				when a.[Model] like '%18%' and a.product_name like '%glacier%' then 'Glacier (Light Blue)'
				when a.[Model] like '%18%' and a.product_name like '%burgundy%' then 'Burgundy (Mid Purple)'

				when (a.[Model] like '%17%' or a.[Model] like '%air%') and a.product_name like '%silver%' then 'Silver'
				when (a.[Model] like '%17%' or a.[Model] like '%air%') and a.product_name like '%white%' then 'White'
				when (a.[Model] like '%17%' or a.[Model] like '%air%') and a.product_name like '%blue%' then 'Blue'
				when (a.[Model] like '%17%' or a.[Model] like '%air%') and a.product_name like '%pink%' then 'Pink'
				when (a.[Model] like '%17%' or a.[Model] like '%air%') and a.product_name like '%orange%' then 'Orange'
				when (a.[Model] like '%17%' or a.[Model] like '%air%') and a.product_name like '%black%' then 'Black'
				when (a.[Model] like '%17%' or a.[Model] like '%air%') and a.product_name like '%lavender%' then 'Purple-Blue'
				when (a.[Model] like '%17%' or a.[Model] like '%air%') and a.product_name like '%sage%' then 'Glass Green'
				when (a.[Model] like '%17%' or a.[Model] like '%air%') and a.product_name like '%gold%' then 'Gold'


				when a.[Model] like '%16%' and a.product_name like '%desert%' then 'Light Yellow'
				when a.[Model] like '%16%' and a.product_name like '%white%' then 'White'
				when a.[Model] like '%16%' and a.product_name like '%Ultramarine%' then 'Blue'
				when a.[Model] like '%16%' and a.product_name like '%pink%' then 'Pink'
				when a.[Model] like '%16%' and a.product_name like '%teal%' then 'Light Green'
				when a.[Model] like '%16%' and a.product_name like '%black%' then 'Black'
				when a.[Model] like '%16%' and a.product_name like '%natural%' then 'Silver'

				when a.[Model] like '%15%' and a.product_name like '%white%' then 'White'
				when a.[Model] like '%15%' and a.product_name like '%black%' then 'Black'
				when a.[Model] like '%15%' and a.product_name like '%natural%' then 'Silver'
				when a.[Model] like '%15%' and a.product_name like '%blue%' then 'Blue'
				when a.[Model] like '%15%' and a.product_name like '%yellow%' then 'Yellow'
				when a.[Model] like '%15%' and a.product_name like '%green%' then 'Green'
				when a.[Model] like '%15%' and a.product_name like '%pink%' then 'Pink'
		
		else 'NA' end as device_color
			
		,*	
from rpt.booking_list a
where	a.category_name = 'iPhone'
		and year(a.booking_datetime) in ('2023','2024','2025','2026') 
		and (a.[Model] like '%15%'
		or a.[Model] like '%16%'
		or a.[Model] like '%17%'
		or a.[Model] like '%air%'
		or a.[Model] like '%18%'
		or a.[Model] like '%duo%')) as main
left join ci.clean_branch br1 on main.booking_branch = br1.Branch_ID
left join ci.clean_branch br2 on main.FinishSalesBranch = br2.Branch_ID













-- ci.creditcard_trn_bank
create view ci.creditcard_trn_bank

as

SELECT CAST(a.[SET DATE] AS date) AS BANK_SETTLEMENT_DATE, CAST(a.[TERMINAL ID] AS varchar) AS BANK_TERMINAL_ID, CAST(a.[MERCHANT ID] AS varchar) 
                  AS BANK_MERCHANT_ID, CAST(a.[APPROVAL CODE] AS varchar) AS BANK_APPROVAL_CODE, CAST(a.[TRANS DATE] AS date) AS BANK_TRAN_DATE, 
                  CAST(a.[TRANS AMT] AS float) AS BANK_TRAN_AMT, CAST(a.TYPE AS varchar) AS BANK_RAW_PAYMENT_TYPE, CAST(a.[FIRST 6-DIGIT] AS varchar) AS BANK_FIRST6, 
                  CAST(a.[LAST 4-DIGIT] AS varchar) AS BANK_LAST4, CAST(a.[STORE ID] AS varchar) AS BANK_STORE_ID, CAST(a.[CC NO_] AS varchar) AS BANK_CC_NO, 
                  CAST(b.PAYMENT_TYPE AS varchar) AS BANK_PAYMENT_TYPE, CAST(b.INSTALLMENT_TYPE AS varchar) AS BANK_INSTALLMENT_TYPE, 
                  CAST(a.[FIRST 6-DIGIT] AS varchar) + 'xxxx' + CAST(a.[LAST 4-DIGIT] AS varchar) AS BANK_CREDIT_CARD_NO, CAST(a.[FIRST 6-DIGIT] AS varchar) 
                  + 'xxxx' + CAST(a.[LAST 4-DIGIT] AS varchar) + '-' + CAST(b.BANK_NAME AS varchar) AS BANK_CREDIT_CARD_NO2, CAST(b.BANK_NAME AS varchar) 
                  AS BANK_BANK_NAME, CAST(a.[TRANS DATE] AS varchar) + '-' + CAST(a.[TERMINAL ID] AS varchar) + '-' + CAST(a.[APPROVAL CODE] AS varchar) 
                  + '-' + CAST(a.[FIRST 6-DIGIT] AS varchar) + '-' + CAST(a.[LAST 4-DIGIT] AS varchar) AS BANK_UNIQUE_KEY, CAST(a.[TRANS DATE] AS varchar) 
                  + '-' + CAST(a.[TERMINAL ID] AS varchar) + '-' + CAST(a.[APPROVAL CODE] AS varchar) + '-' + CAST(a.[LAST 4-DIGIT] AS varchar) AS BANK_JOIN_KEY
FROM     rpt.raw_bank_trans AS a LEFT OUTER JOIN
                  ci.trn_category_BANK AS b ON a.TYPE = b.TYPE
WHERE  (YEAR(a.[TRANS DATE]) IN (YEAR(CURRENT_TIMESTAMP), YEAR(CURRENT_TIMESTAMP) - 1)) AND (b.PAYMENT_TYPE = 'Credit Card')



-- ci.creditcard_trn_itec
create view ci.creditcard_trn_itec

as 

SELECT CAST(a.SalesId AS int) AS ITEC_SALEID, CAST(a.[STORE ID] AS int) AS ITEC_SALE_BRANCH, CAST(a.TYPE AS varchar) AS ITEC_RAW_PAYMENT_TYPE, 
                  CAST(a.[LAST 4-DIGIT] AS varchar) AS ITEC_LAST4, CAST(a.[APPROVAL CODE] AS varchar) AS ITEC_APPROVAL_CODE, CAST(a.[TRANS AMT] AS float) 
                  AS ITEC_TRAN_AMT, CAST(a.[TERMINAL ID] AS varchar) AS ITEC_TERMINAL_ID, CAST(a.[TRANS DATE] AS date) AS ITEC_TRN_DATE, CAST(b.PAYMENT_TYPE AS varchar) 
                  AS ITEC_PAYMENT_TYPE, CAST(b.INSTALLMENT_TYPE AS varchar) AS ITEC_INSTALLMENT_TYPE, CAST(b.BANK_NAME AS varchar) AS ITEC_BANK_NAME, 
                  CAST(c.DocRef AS varchar) AS ITEC_DOCREF, CAST(c.TAX_Invoice AS varchar) AS ITEC_TAX_INVOICE_NO, CAST(c.Invoice_Name AS varchar) 
                  AS ITEC_CUSTOMER_INVOICE_NAME, CAST(c.Sales_Officer AS int) AS ITEC_SALE_OFFICER_ID, CAST(d.OfficerName AS varchar) AS ITEC_SALE_OFFICER_NAME, 
                  CAST(d.Status AS varchar) AS ITEC_SALE_OFFICER_STATUS, CAST(e.memcode AS varchar) AS ITEC_MEMBER_CODE, CAST(e.crmid AS varchar) AS ITEC_CRM_ID, 
                  CAST(e.Name AS varchar) AS ITEC_CUSTOMER_NAME, CAST(a.[TRANS DATE] AS varchar) + '-' + CAST(a.[TERMINAL ID] AS varchar) 
                  + '-' + CAST(a.[APPROVAL CODE] AS varchar) + '-' + CAST(a.[LAST 4-DIGIT] AS varchar) AS ITEC_JOIN_KEY
FROM     rpt.fact_bank_itec AS a LEFT OUTER JOIN
                  ci.trn_category_ITEC AS b ON a.TYPE = b.TYPE LEFT OUTER JOIN
                  rpt.dim_sales_header_itec AS c ON a.SalesId = c.SalesID AND a.[STORE ID] = c.SalesBranch LEFT OUTER JOIN
                  rpt.dim_officer_itec AS d ON c.Sales_Officer = d.OfficerID LEFT OUTER JOIN
                  rpt.dim_mem_itec AS e ON a.SalesId = e.salesid AND a.[STORE ID] = e.salesbranch
WHERE  (YEAR(a.[TRANS DATE]) IN (YEAR(CURRENT_TIMESTAMP), YEAR(CURRENT_TIMESTAMP) - 1)) AND (b.PAYMENT_TYPE = 'Credit Card')

-- ci.creditcard_trn_summary
create view ci.creditcard_trn_summary

as

SELECT aa.BANK_JOIN_KEY, bb.ITEC_CNT_TRN, bb.ITEC_CNT_BRANCH, bb.ITEC_CNT_CUST_NAME, bb.ITEC_CNT_INVOICE, bb.ITEC_CNT_INVOICE_NAME, 
                  bb.ITEC_CNT_SALE_OFFICER_NAME, CASE WHEN bb.ITEC_CNT_TRN > 1 THEN 'Potential Fraud' ELSE 'Normal' END AS Split_Bill, 
                  CASE WHEN bb.ITEC_CNT_BRANCH > 1 THEN 'Potential Fraud' ELSE 'Normal' END AS Multiple_Branch, 
                  CASE WHEN bb.ITEC_CNT_CUST_NAME > 1 THEN 'Potential Fraud' ELSE 'Normal' END AS Multiple_Customer_name, 
                  CASE WHEN bb.ITEC_CNT_INVOICE > 1 THEN 'Potential Fraud' ELSE 'Normal' END AS Multiple_InvoiceNo, 
                  CASE WHEN bb.ITEC_CNT_INVOICE_NAME > 1 THEN 'Potential Fraud' ELSE 'Normal' END AS Multiple_Invoice_Name, 
                  CASE WHEN bb.ITEC_CNT_SALE_OFFICER_NAME > 1 THEN 'Potential Fraud' ELSE 'Normal' END AS Multiple_SaleOfficer
FROM     (SELECT BANK_JOIN_KEY
                  FROM      ci.creditcard_trn_bank AS a
                  GROUP BY BANK_JOIN_KEY) AS aa LEFT OUTER JOIN
                      (SELECT ITEC_JOIN_KEY, COUNT(ITEC_JOIN_KEY) AS ITEC_CNT_TRN, COUNT(DISTINCT ITEC_SALE_BRANCH) AS ITEC_CNT_BRANCH, 
                                         COUNT(DISTINCT ITEC_CUSTOMER_NAME) AS ITEC_CNT_CUST_NAME, COUNT(DISTINCT ITEC_TAX_INVOICE_NO) AS ITEC_CNT_INVOICE, 
                                         COUNT(DISTINCT ITEC_CUSTOMER_INVOICE_NAME) AS ITEC_CNT_INVOICE_NAME, COUNT(DISTINCT ITEC_SALE_OFFICER_NAME) 
                                         AS ITEC_CNT_SALE_OFFICER_NAME
                       FROM      ci.creditcard_trn_itec AS b
                       GROUP BY ITEC_JOIN_KEY) AS bb ON aa.BANK_JOIN_KEY = bb.ITEC_JOIN_KEY

-- ci.itec_sale_train_ai

create view  ci.itec_sale_train_ai
as
select	cast(a.SalesCrDatetime as date) as sale_date
		,cast(a.SalesBranch as nvarchar) as branch_id
		,cast(a.ItemId as nvarchar) as product_id
		,cast(b.BranchType as nvarchar) as channel
		,cast(a.[SalesQty] as int) as units
		,cast(a.SalesAmount as float) as sale_amt
		,cast(a.CostAmount as float) as cost_amt
		,cast(a.GPAmount as float) as gp_amount
		,cast(b.CleanBranchName as nvarchar) as branch_name
		,cast(b.Region_EN as nvarchar) as region
		,cast(b.Province_EN as nvarchar) as province
		,cast(c.ItemName as nvarchar) as item_name
		,cast(c.Brand as nvarchar) as brand
		,cast(c.CategoryName as nvarchar) as category
		,cast(c.SubCategoryName as nvarchar) as sub_category
FROM [_db1_3f9c2a7e-8b41-4d6f-9c25-1a7e5c0d2b8f].[rpt].[fact_sales_itec] a
left join ci.clean_branch b on a.SalesBranch = b.Branch_ID
left join ci.clean_item_category_itec c on a.ItemId = c.ItemId


-- ci.thailand_map
create view thailand_map
as
select *
from (
		values
		('Bangkok','Central',N'กรุงเทพมหานคร',N'ภาคกลาง'),
		('Kanchanaburi','Central',N'กาญจนบุรี',N'ภาคกลาง'),
		('Chanthaburi','Central',N'จันทบุรี',N'ภาคกลาง'),
		('Chachoengsao','Central',N'ฉะเชิงเทรา',N'ภาคกลาง'),
		('Chonburi','Central',N'ชลบุรี',N'ภาคกลาง'),
		('Chainat','Central',N'ชัยนาท',N'ภาคกลาง'),
		('Trat','Central',N'ตราด',N'ภาคกลาง'),
		('Nakhon Nayok','Central',N'นครนายก',N'ภาคกลาง'),
		('Nakhon Pathom','Central',N'นครปฐม',N'ภาคกลาง'),
		('Nonthaburi','Central',N'นนทบุรี',N'ภาคกลาง'),
		('Lopburi','Central',N'ลพบุรี',N'ภาคกลาง'),
		('Kamphaeng Phet','North',N'กำแพงเพชร',N'ภาคเหนือ'),
		('Chiang Rai','North',N'เชียงราย',N'ภาคเหนือ'),
		('Chiang Mai','North',N'เชียงใหม่',N'ภาคเหนือ'),
		('Tak','North',N'ตาก',N'ภาคเหนือ'),
		('Nakhon Sawan','North',N'นครสวรรค์',N'ภาคเหนือ'),
		('Nan','North',N'น่าน',N'ภาคเหนือ'),
		('Phayao','North',N'พะเยา',N'ภาคเหนือ'),
		('Phichit','North',N'พิจิตร',N'ภาคเหนือ'),
		('Phitsanulok','North',N'พิษณุโลก',N'ภาคเหนือ'),
		('Phetchabun','North',N'เพชรบูรณ์',N'ภาคเหนือ'),
		('Kalasin','Northeast',N'กาฬสินธุ์',N'ภาคตะวันออกเฉียงเหนือ'),
		('Khon Kaen','Northeast',N'ขอนแก่น',N'ภาคตะวันออกเฉียงเหนือ'),
		('Nakhon Phanom','Northeast',N'นครพนม',N'ภาคตะวันออกเฉียงเหนือ'),
		('Nakhon Ratchasima','Northeast',N'นครราชสีมา',N'ภาคตะวันออกเฉียงเหนือ'),
		('Buriram','Northeast',N'บุรีรัมย์',N'ภาคตะวันออกเฉียงเหนือ'),
		('Bueng Kan','Northeast',N'บึงกาฬ',N'ภาคตะวันออกเฉียงเหนือ'),
		('Maha Sarakham','Northeast',N'มหาสารคาม',N'ภาคตะวันออกเฉียงเหนือ'),
		('Mukdahan','Northeast',N'มุกดาหาร',N'ภาคตะวันออกเฉียงเหนือ'),
		('Yasothon','Northeast',N'ยโสธร',N'ภาคตะวันออกเฉียงเหนือ'),
		('Roi Et','Northeast',N'ร้อยเอ็ด',N'ภาคตะวันออกเฉียงเหนือ'),
		('Krabi','South',N'กระบี่',N'ภาคใต้'),
		('Chumphon','South',N'ชุมพร',N'ภาคใต้'),
		('Trang','South',N'ตรัง',N'ภาคใต้'),
		('Nakhon Si Thammarat','South',N'นครศรีธรรมราช',N'ภาคใต้'),
		('Pattani','South',N'ปัตตานี',N'ภาคใต้'),
		('Phang Nga','South',N'พังงา',N'ภาคใต้'),
		('Phatthalung','South',N'พัทลุง',N'ภาคใต้'),
		('Phuket','South',N'ภูเก็ต',N'ภาคใต้'),
		('Yala','South',N'ยะลา',N'ภาคใต้'),
		('Ranong','South',N'ระนอง',N'ภาคใต้'),
		('Narathiwat','South',N'นราธิวาส',N'ภาคใต้'),
		('Songkhla','South',N'สงขลา',N'ภาคใต้'),
		('Satun','South',N'สตูล',N'ภาคใต้'),
		('Surat Thani','South',N'สุราษฎร์ธานี',N'ภาคใต้'),
		('Chaiyaphum','Northeast',N'ชัยภูมิ',N'ภาคตะวันออกเฉียงเหนือ'),
		('Loei','Northeast',N'เลย',N'ภาคตะวันออกเฉียงเหนือ'),
		('Sisaket','Northeast',N'ศรีสะเกษ',N'ภาคตะวันออกเฉียงเหนือ'),
		('Sakon Nakhon','Northeast',N'สกลนคร',N'ภาคตะวันออกเฉียงเหนือ'),
		('Surin','Northeast',N'สุรินทร์',N'ภาคตะวันออกเฉียงเหนือ'),
		('Nong Khai','Northeast',N'หนองคาย',N'ภาคตะวันออกเฉียงเหนือ'),
		('Nong Bua Lamphu','Northeast',N'หนองบัวลำภู',N'ภาคตะวันออกเฉียงเหนือ'),
		('Udon Thani','Northeast',N'อุดรธานี',N'ภาคตะวันออกเฉียงเหนือ'),
		('Ubon Ratchathani','Northeast',N'อุบลราชธานี',N'ภาคตะวันออกเฉียงเหนือ'),
		('Amnat Charoen','Northeast',N'อำนาจเจริญ',N'ภาคตะวันออกเฉียงเหนือ'),
		('Phrae','North',N'แพร่',N'ภาคเหนือ'),
		('Mae Hong Son','North',N'แม่ฮ่องสอน',N'ภาคเหนือ'),
		('Lampang','North',N'ลำปาง',N'ภาคเหนือ'),
		('Lamphun','North',N'ลำพูน',N'ภาคเหนือ'),
		('Sukhothai','North',N'สุโขทัย',N'ภาคเหนือ'),
		('Uttaradit','North',N'อุตรดิตถ์',N'ภาคเหนือ'),
		('Uthai Thani','North',N'อุทัยธานี',N'ภาคเหนือ'),
		('Pathum Thani','Central',N'ปทุมธานี',N'ภาคกลาง'),
		('Prachuap Khiri Khan','Central',N'ประจวบคีรีขันธ์',N'ภาคกลาง'),
		('Prachinburi','Central',N'ปราจีนบุรี',N'ภาคกลาง'),
		('Phetchaburi','Central',N'เพชรบุรี',N'ภาคกลาง'),
		('Rayong','Central',N'ระยอง',N'ภาคกลาง'),
		('Ratchaburi','Central',N'ราชบุรี',N'ภาคกลาง'),
		('Samut Prakan','Central',N'สมุทรปราการ',N'ภาคกลาง'),
		('Samut Songkhram','Central',N'สมุทรสงคราม',N'ภาคกลาง'),
		('Samut Sakhon','Central',N'สมุทรสาคร',N'ภาคกลาง'),
		('Saraburi','Central',N'สระบุรี',N'ภาคกลาง'),
		('Sa Kaeo','Central',N'สระแก้ว',N'ภาคกลาง'),
		('Sing Buri','Central',N'สิงห์บุรี',N'ภาคกลาง'),
		('Suphan Buri','Central',N'สุพรรณบุรี',N'ภาคกลาง'),
		('Ang Thong','Central',N'อ่างทอง',N'ภาคกลาง'),
		('Phra Nakhon Si Ayutthaya','Central',N'พระนครศรีอยุธยา',N'ภาคกลาง')
) as T (Province_EN, Region_EN, Province_TH, Region_TH)


-- ci.clean_category_ITEC
create view ci.clean_category_ITEC
as
select *
from

(values
		(N'2-in-1 Notebook' ,N'LENOVO 2-IN-1 NOTEBOOK' ,N'Notebook' ,N'Two In One Notebook'),
(N'Adapter' ,N'ADAPTERS' ,N'Adapter' ,N'Adapter'),
(N'Adapter' ,N'BEBE PHONE' ,N'Adapter' ,N'Adapter'),
(N'Adapter' ,N'CAR CHARGER' ,N'Adapter' ,N'Car Charger'),
(N'Adapter' ,N'MAEWANG ADAPTER' ,N'Adapter' ,N'Maewang Adapter'),
(N'Adapter' ,N'WALL CHARGER' ,N'Adapter' ,N'Wall Charger'),
(N'Adapter' ,N'WIRELESS CHARGER' ,N'Adapter' ,N'Wireless Charger'),
(N'All-In-One' ,N'ACER ALL-IN-ONE' ,N'All In One PC' ,N'All In One Desktop PC'),
(N'All-In-One' ,N'LENOVO ALL-IN-ONE' ,N'All In One PC' ,N'All In One Desktop PC'),
(N'APP Enabled-Accessory' ,N'DEMO APP ENABLED-ACCESSORY' ,N'APP Enabled Accessory' ,N'DEMO APP ENABLED-ACCESSORY'),
(N'APP Enabled-Accessory' ,N'GADGET' ,N'APP Enabled Accessory' ,N'GADGET'),
(N'APP Enabled-Accessory' ,N'HEALTH' ,N'APP Enabled Accessory' ,N'HEALTH'),
(N'APP Enabled-Accessory' ,N'HEALTH & WELLNESS' ,N'APP Enabled Accessory' ,N'HEALTH & WELLNESS'),
(N'APP Enabled-Accessory' ,N'HOBBY & ENTERTAINMENT' ,N'APP Enabled Accessory' ,N'HOBBY & ENTERTAINMENT'),
(N'APP Enabled-Accessory' ,N'HOME' ,N'APP Enabled Accessory' ,N'HOME'),
(N'APP Enabled-Accessory' ,N'HOME AUTOMATION' ,N'APP Enabled Accessory' ,N'HOME AUTOMATION'),
(N'APP Enabled-Accessory' ,N'HOME EQUIPMENT' ,N'APP Enabled Accessory' ,N'HOME EQUIPMENT'),
(N'APP Enabled-Accessory' ,N'PREMIUM APP ENABLED-ACCESSORY' ,N'APP Enabled Accessory' ,N'PREMIUM APP ENABLED-ACCESSORY'),
(N'APP Enabled-Accessory' ,N'TOY' ,N'APP Enabled Accessory' ,N'TOY'),
(N'Apple' ,N'NULL' ,N'Others' ,N'Others'),
(N'Apple' ,N'ACC APPLE CARE/ SOFTWARE' ,N'Software' ,N'Apple Software'),
(N'Apple' ,N'ACC APPLE CPU' ,N'Accessory' ,N'Apple Accessory'),
(N'Apple' ,N'ACC APPLE CPU-DEMO' ,N'Accessory' ,N'Apple Accessory'),
(N'Apple' ,N'ACC APPLE IPAD' ,N'Accessory' ,N'Apple Accessory I-PAD'),
(N'Apple' ,N'ACC APPLE IPOD' ,N'Accessory' ,N'Apple Accessory I-POD'),
(N'Apple' ,N'ACC APPLE IPOD-DEMO' ,N'Accessory' ,N'Apple Accessory I-POD'),
(N'Apple' ,N'APPLE ACC IPHONE - DEMO' ,N'Accessory' ,N'Apple Accessory I-PHONE'),
(N'Apple' ,N'APPLE CPU' ,N'Apple CPU' ,N'Apple MacBook or IMac or Others   '),
(N'Apple' ,N'APPLE CPU-DEMO' ,N'Apple CPU' ,N'Apple MacBook or IMac or Others   '),
(N'Apple' ,N'APPLE IPAD' ,N'Tablet' ,N'Apple I-PAD'),
(N'Apple' ,N'APPLE IPHONE SIM' ,N'Accessory' ,N'Apple Accessory'),
(N'Apple' ,N'APPLE IPOD' ,N'Accessory' ,N'Apple Accessory I-POD'),
(N'Apple' ,N'APPLE IPOD-DEMO' ,N'Accessory' ,N'Apple Accessory I-POD'),
(N'Apple' ,N'APPLE SERVICE' ,N'Apple Service' ,N'Apple Service Component'),
(N'Apple' ,N'ETC' ,N'Others' ,N'Others'),
(N'Apple Acc for iPad & iPhone' ,N'ADAPTERS' ,N'Adapter' ,N'Adapter'),
(N'Apple Acc for iPad & iPhone' ,N'ALL IOS ACC' ,N'Accessory' ,N'Apple Accessory I-PAD'),
(N'Apple Acc for iPad & iPhone' ,N'APPLE ADAPTERS' ,N'Adapter' ,N'Adapter I-PAD and I-PHONE'),
(N'Apple Acc for iPad & iPhone' ,N'APPLE PENCIL AND IPAD MAGIC KEYBOARD' ,N'Accessory' ,N'Apple Pencil and I-PAD Keyboard'),
(N'Apple Acc for iPad & iPhone' ,N'CABLES' ,N'Accessory' ,N'Apple Accessory Cable'),
(N'Apple Acc for iPad & iPhone' ,N'DOCK & DOCK ADAPTERS' ,N'Accessory' ,N'Apple Accessory Dock'),
(N'Apple Acc for iPad & iPhone' ,N'MAEWANG APPLE ACC FOR IPAD & IPHONE' ,N'Adapter' ,N'Adapter'),
(N'Apple Acc for iPad & iPhone' ,N'POWER' ,N'Adapter' ,N'Adapter'),
(N'Apple Acc for iPad & iPhone' ,N'PROMOTION CODE' ,N'Promotion' ,N'Promotion'),
(N'Apple Acc for iPad & iPhone' ,N'PROMOTION CODE FOR IPAD & IPHONE' ,N'Promotion' ,N'Promotion'),
(N'Apple Acc for iPad & iPhone' ,N'UTILITIES' ,N'Accessory' ,N'Apple Accessory'),
(N'Apple Acc for iPad & iPhone' ,N'WIRELESS CHARGERS' ,N'Adapter' ,N'Wireless Charger'),
(N'Apple Acc for Mac' ,N'ACC AIRPORT & APPLE TV' ,N'Accessory' ,N'Apple Accessory MAC'),
(N'Apple Acc for Mac' ,N'ACC CABLE & ADAPTER' ,N'Adapter' ,N'Apple Accessory MAC'),
(N'Apple Acc for Mac' ,N'ACC KEYBOARD MOUSE & TRACKPAD' ,N'Accessory' ,N'Apple Accessory Keyboard and Mouse'),
(N'Apple Acc for Mac' ,N'PROMOTION' ,N'Promotion' ,N'Promotion'),
(N'Apple Acc for Watch' ,N'ACC WATCH ALPINE LOOP' ,N'Accessory' ,N'Apple Accessory Watch'),
(N'Apple Acc for Watch' ,N'ACC WATCH CABLE' ,N'Accessory' ,N'Apple Accessory Watch'),
(N'Apple Acc for Watch' ,N'ACC WATCH LEATHER LINK' ,N'Accessory' ,N'Apple Accessory Watch'),
(N'Apple Acc for Watch' ,N'ACC WATCH LINK BRACELET' ,N'Accessory' ,N'Apple Accessory Watch'),
(N'Apple Acc for Watch' ,N'ACC WATCH MAGNATIC LINK' ,N'Accessory' ,N'Apple Accessory Watch'),
(N'Apple Acc for Watch' ,N'ACC WATCH MILANESE LOOP' ,N'Accessory' ,N'Apple Accessory Watch'),
(N'Apple Acc for Watch' ,N'ACC WATCH MODERN BUCKLE' ,N'Accessory' ,N'Apple Accessory Watch'),
(N'Apple Acc for Watch' ,N'ACC WATCH NYLON BAND' ,N'Accessory' ,N'Apple Accessory Watch'),
(N'Apple Acc for Watch' ,N'ACC WATCH OCEAN BAND' ,N'Accessory' ,N'Apple Accessory Watch'),
(N'Apple Acc for Watch' ,N'ACC WATCH PROMOTION' ,N'Accessory' ,N'Apple Accessory Watch'),
(N'Apple Acc for Watch' ,N'ACC WATCH SPORT BAND' ,N'Accessory' ,N'Apple Accessory Watch'),
(N'Apple Acc for Watch' ,N'ACC WATCH SPORT LOOP BAND' ,N'Accessory' ,N'Apple Accessory Watch'),
(N'Apple Acc for Watch' ,N'ACC WATCH TRAIL LOOP' ,N'Accessory' ,N'Apple Accessory Watch'),
(N'Apple Acc TV Home & Audio' ,N'AIRPODS & AIRPODS PRO' ,N'Accessory' ,N'Apple Accessory Home and Audio'),
(N'Apple Acc TV Home & Audio' ,N'AIRPODS MAX' ,N'Accessory' ,N'Apple Accessory Home and Audio'),
(N'Apple Acc TV Home & Audio' ,N'AIRTAGS' ,N'Accessory' ,N'Apple Accessory Home and Audio'),
(N'Apple Acc TV Home & Audio' ,N'APPLE TV' ,N'Accessory' ,N'Apple Accessory Home and Audio'),
(N'Apple Acc TV Home & Audio' ,N'EARPODS' ,N'Accessory' ,N'Apple Accessory Home and Audio'),
(N'Apple Acc TV Home & Audio' ,N'HOMEPOD' ,N'Accessory' ,N'Apple Accessory Home and Audio'),
(N'Apple Care' ,N'APP FOR APPLE WATCH' ,N'Apple Care' ,N'Apple Care Watch'),
(N'Apple Care' ,N'APP FOR HEADPHONES' ,N'Apple Care' ,N'Apple Care Headphone'),
(N'Apple Care' ,N'APP FOR IPAD' ,N'Apple Care' ,N'Apple Care I-PAD'),
(N'Apple Care' ,N'APP FOR IPHONE' ,N'Apple Care' ,N'Apple Care I-PHONE'),
(N'Apple Care' ,N'APP FOR IPOD' ,N'Apple Care' ,N'Apple Care I-POD'),
(N'Apple Care' ,N'APP FOR MAC' ,N'Apple Care' ,N'Apple Care MAC'),
(N'Apple Care' ,N'APP FOR OS SUPPORT' ,N'Apple Care' ,N'Apple Care OS Support'),
(N'Apple Care' ,N'PROMOTION CODE FOR APPLE CARE' ,N'Apple Care' ,N'Apple Care Promotion'),
(N'Apple Case & Protection' ,N'ACC WATCH STAINLESS STEEL ALLOY BAND' ,N'Accessory' ,N'Apple Accessory Watch Case'),
(N'Apple Case & Protection' ,N'AIRTAG ACCESSORIES' ,N'Accessory' ,N'Apple Accessory AIRTAG Case'),
(N'Apple Case & Protection' ,N'APPLE CASE PROMO' ,N'Accessory' ,N'Apple Accessory Promotion for Case'),
(N'Apple Case & Protection' ,N'CASING BEATS IPHONE 17' ,N'Accessory' ,N'Apple Accessory I-PHONE 17 Case'),
(N'Apple Case & Protection' ,N'CASING BEATS IPHONE 17 PRO' ,N'Accessory' ,N'Apple Accessory I-PHONE 17 Pro Case'),
(N'Apple Case & Protection' ,N'CASING BEATS IPHONE 17 PRO MAX' ,N'Accessory' ,N'Apple Accessory I-PHONE 17 ProMax Case'),
(N'Apple Case & Protection' ,N'CASING BEATS IPHONE 17E' ,N'Accessory' ,N'Apple Accessory I-PHONE 17 E Case'),
(N'Apple Case & Protection' ,N'CASING BEATS IPHONE AIR' ,N'Accessory' ,N'Apple Accessory I-PHONE AIR Case'),
(N'Apple Case & Protection' ,N'CASING IPAD 10TH GEN' ,N'Accessory' ,N'Apple Accessory I-PAD 10th Case'),
(N'Apple Case & Protection' ,N'CASING IPAD 11TH GEN (2025)' ,N'Accessory' ,N'Apple Accessory I-PAD 11th Case'),
(N'Apple Case & Protection' ,N'CASING IPAD AIR 1' ,N'Accessory' ,N'Apple Accessory I-PAD AIR 1 Case'),
(N'Apple Case & Protection' ,N'CASING IPAD AIR 11 M2 AND M3' ,N'Accessory' ,N'Apple Accessory I-PAD AIR 11 M2 AND M3 Case'),
(N'Apple Case & Protection' ,N'CASING IPAD AIR 13 M2 AND M3' ,N'Accessory' ,N'Apple Accessory I-PAD IPAD AIR 13 M2 AND M3 Case'),
(N'Apple Case & Protection' ,N'CASING IPAD AIR 3RD' ,N'Accessory' ,N'Apple Accessory I-PAD AIR 3rd Case'),
(N'Apple Case & Protection' ,N'CASING IPAD AIR 4TH' ,N'Accessory' ,N'Apple Accessory I-PAD AIR 4th Case'),
(N'Apple Case & Protection' ,N'CASING IPAD AIR 5TH' ,N'Accessory' ,N'Apple Accessory I-PAD AIR 5th Case'),
(N'Apple Case & Protection' ,N'CASING IPAD LARGE' ,N'Accessory' ,N'Apple Accessory I-PAD Large Case'),
(N'Apple Case & Protection' ,N'CASING IPAD MINI' ,N'Accessory' ,N'Apple Accessory I-PAD Mini Case'),
(N'Apple Case & Protection' ,N'CASING IPAD MINI 1' ,N'Accessory' ,N'Apple Accessory I-PAD Mini 1 Case'),
(N'Apple Case & Protection' ,N'CASING IPAD MINI 5' ,N'Accessory' ,N'Apple Accessory I-PAD Mini 5 Case'),
(N'Apple Case & Protection' ,N'CASING IPAD MINI 6' ,N'Accessory' ,N'Apple Accessory I-PAD Mini 6 Case'),
(N'Apple Case & Protection' ,N'CASING IPAD MINI A 17 PRO' ,N'Accessory' ,N'Apple Accessory I-PAD Mini A 17 Pro Case'),
(N'Apple Case & Protection' ,N'CASING IPAD MINI4 SILICONE CASE BACK' ,N'Accessory' ,N'Apple Accessory I-PAD Mini 4 Case'),
(N'Apple Case & Protection' ,N'CASING IPAD PRO 10.5' ,N'Accessory' ,N'Apple Accessory I-PAD Pro 10.5 Case'),
(N'Apple Case & Protection' ,N'CASING IPAD PRO 11 1ST GEN' ,N'Accessory' ,N'Apple Accessory I-PAD Pro 11 1st Gen Case'),
(N'Apple Case & Protection' ,N'CASING IPAD PRO 11 2ND GEN' ,N'Accessory' ,N'Apple Accessory I-PAD Pro 11 2nd Gen Case'),
(N'Apple Case & Protection' ,N'CASING IPAD PRO 11 3RD GEN' ,N'Accessory' ,N'Apple Accessory I-PAD Pro 11 3rd Gen Case'),
(N'Apple Case & Protection' ,N'CASING IPAD PRO 11 4TH GEN' ,N'Accessory' ,N'Apple Accessory I-PAD Pro 11 4th Gen Case'),
(N'Apple Case & Protection' ,N'CASING IPAD PRO 11 M4 AND M5 5TH GEN (2024)' ,N'Accessory' ,N'Apple Accessory I-PAD Pro 11 M4 and M5 5th Gen Case'),
(N'Apple Case & Protection' ,N'CASING IPAD PRO 12.9' ,N'Accessory' ,N'Apple Accessory I-PAD Pro 12.9 Case'),
(N'Apple Case & Protection' ,N'CASING IPAD PRO 12.9 3RD GEN' ,N'Accessory' ,N'Apple Accessory I-PAD Pro 12.9 3rd Case'),
(N'Apple Case & Protection' ,N'CASING IPAD PRO 12.9 4TH GEN' ,N'Accessory' ,N'Apple Accessory I-PAD Pro 12.9 4th Case'),
(N'Apple Case & Protection' ,N'CASING IPAD PRO 12.9 5TH GEN' ,N'Accessory' ,N'Apple Accessory I-PAD Pro 12.9 5th Case'),
(N'Apple Case & Protection' ,N'CASING IPAD PRO 12.9 6TH GEN' ,N'Accessory' ,N'Apple Accessory I-PAD Pro 12.9 6th Case'),
(N'Apple Case & Protection' ,N'CASING IPAD PRO 13 M4 AND M5 7TH GEN (2024)' ,N'Accessory' ,N'Apple Accessory I-PAD Pro 13 M4 and M5 5th Gen Case'),
(N'Apple Case & Protection' ,N'CASING IPAD PRO 9.7' ,N'Accessory' ,N'Apple Accessory I-PAD Pro 9.7 Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 11' ,N'Accessory' ,N'Apple Accessory I-PHONE 11 Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 11 PRO' ,N'Accessory' ,N'Apple Accessory I-PHONE 11 Pro Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 11 PRO MAX' ,N'Accessory' ,N'Apple Accessory I-PHONE 11 Pro Max Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 11 PRO MAX SILICONE' ,N'Accessory' ,N'Apple Accessory I-PHONE 11 Pro Max Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 11 PRO SILICONE' ,N'Accessory' ,N'Apple Accessory I-PHONE 11 Pro Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 12 MINI' ,N'Accessory' ,N'Apple Accessory I-PHONE 12 Mini Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 12 PRO MAX' ,N'Accessory' ,N'Apple Accessory I-PHONE 12 Pro Max Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 12/12 PRO' ,N'Accessory' ,N'Apple Accessory I-PHONE 12 Pro Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 13' ,N'Accessory' ,N'Apple Accessory I-PHONE 13 Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 13 MINI' ,N'Accessory' ,N'Apple Accessory I-PHONE 13 Mini Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 13 PRO' ,N'Accessory' ,N'Apple Accessory I-PHONE 13 Pro Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 13 PRO MAX' ,N'Accessory' ,N'Apple Accessory I-PHONE 13 Pro Max Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 14' ,N'Accessory' ,N'Apple Accessory I-PHONE 14 Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 14 PLUS' ,N'Accessory' ,N'Apple Accessory I-PHONE 14 Plus Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 14 PRO' ,N'Accessory' ,N'Apple Accessory I-PHONE 14 Pro Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 14 PRO MAX' ,N'Accessory' ,N'Apple Accessory I-PHONE 14 Pro Max Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 15' ,N'Accessory' ,N'Apple Accessory I-PHONE 15 Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 15 PLUS' ,N'Accessory' ,N'Apple Accessory I-PHONE 15 Plus Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 15 PRO' ,N'Accessory' ,N'Apple Accessory I-PHONE 15 Pro Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 15 PRO MAX' ,N'Accessory' ,N'Apple Accessory I-PHONE 15 Pro Max Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 16' ,N'Accessory' ,N'Apple Accessory I-PHONE 16 Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 16 PLUS' ,N'Accessory' ,N'Apple Accessory I-PHONE 16 Plus Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 16 PRO' ,N'Accessory' ,N'Apple Accessory I-PHONE 16 Pro Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 16 PRO MAX' ,N'Accessory' ,N'Apple Accessory I-PHONE 16 Pro Max Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 16E' ,N'Accessory' ,N'Apple Accessory I-PHONE 16E Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 17' ,N'Accessory' ,N'Apple Accessory I-PHONE 17 Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 17 PRO' ,N'Accessory' ,N'Apple Accessory I-PHONE 17 Pro Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 17 PRO MAX' ,N'Accessory' ,N'Apple Accessory I-PHONE 17 Pro Max Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 17E' ,N'Accessory' ,N'Apple Accessory I-PHONE 17E Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 4S' ,N'Accessory' ,N'Apple Accessory I-PHONE 4S Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 5C' ,N'Accessory' ,N'Apple Accessory I-PHONE 5C Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 5S' ,N'Accessory' ,N'Apple Accessory I-PHONE 5S Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 6' ,N'Accessory' ,N'Apple Accessory I-PHONE 6 Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 6 PLUS' ,N'Accessory' ,N'Apple Accessory I-PHONE 6 Plus Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 6S' ,N'Accessory' ,N'Apple Accessory I-PHONE 6S Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 6S PLUS' ,N'Accessory' ,N'Apple Accessory I-PHONE 6S Plus Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 7' ,N'Accessory' ,N'Apple Accessory I-PHONE 7 Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 7 PLUS' ,N'Accessory' ,N'Apple Accessory I-PHONE 7 Plus Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 8/7 LEATHER' ,N'Accessory' ,N'Apple Accessory I-PHONE 7&8 Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 8/7 PLUS' ,N'Accessory' ,N'Apple Accessory I-PHONE 7&8 Plus Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 8/7 PLUS LEATHER' ,N'Accessory' ,N'Apple Accessory I-PHONE 7&8 Plus Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 8/7 PLUS SILICONE' ,N'Accessory' ,N'Apple Accessory I-PHONE 7&8 Plus Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE 8/7 SILICONE' ,N'Accessory' ,N'Apple Accessory I-PHONE 7&8 Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE AIR' ,N'Accessory' ,N'Apple Accessory I-PHONE AIR Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE SE' ,N'Accessory' ,N'Apple Accessory I-PHONE SE Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE SMART BATTERY CASE' ,N'Accessory' ,N'Apple Accessory I-PHONE Smart Battery Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE X' ,N'Accessory' ,N'Apple Accessory I-PHONE X Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE X SILICONE' ,N'Accessory' ,N'Apple Accessory I-PHONE X Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE XR' ,N'Accessory' ,N'Apple Accessory I-PHONE XR Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE XS' ,N'Accessory' ,N'Apple Accessory I-PHONE XS Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE XS LEATHER' ,N'Accessory' ,N'Apple Accessory I-PHONE XS Case'),
(N'Apple Case & Protection' ,N'CASING IPHONE XS MAX' ,N'Accessory' ,N'Apple Accessory I-PHONE XS MAX Case'),
(N'Apple Case & Protection' ,N'CASING MACBOOK' ,N'Accessory' ,N'Apple Accessory MACBook Case'),
(N'Apple Case & Protection' ,N'CASING NEW IPAD 2017' ,N'Accessory' ,N'Apple Accessory I-PAD Case'),
(N'Apple Case & Protection' ,N'CASING PENCIL' ,N'Accessory' ,N'Apple Accessory Pencil Case'),
(N'Apple Case & Protection' ,N'CROSSBODY STRAP' ,N'Accessory' ,N'Apple Accessory Body Strap'),
(N'Apple Case & Protection' ,N'MAGIC KEYBOARD' ,N'Accessory' ,N'Apple Accessory Keyboard'),
(N'Apple Case & Protection' ,N'PROMOTION CODE' ,N'Accessory' ,N'Apple Accessory Promotion for Case'),
(N'Apple Case & Protection' ,N'SMART CASE IPAD' ,N'Accessory' ,N'Apple Accessory I-PAD Smart Case'),
(N'Apple Case & Protection' ,N'SMART CASE IPAD AIR 1' ,N'Accessory' ,N'Apple Accessory I-PAD Air 1 Case'),
(N'Apple Case & Protection' ,N'SMART CASE IPAD AIR 2' ,N'Accessory' ,N'Apple Accessory I-PAD Air 2 Case'),
(N'Apple Case & Protection' ,N'SMART CASE IPAD MINI 1' ,N'Accessory' ,N'Apple Accessory I-PAD Mini 1 Case'),
(N'Apple Case & Protection' ,N'SMART CASE IPAD MINI 3' ,N'Accessory' ,N'Apple Accessory I-PAD Mini 3 Case'),
(N'Apple Case & Protection' ,N'SMART COVER AIR' ,N'Accessory' ,N'Apple Accessory I-PAD Air Case Smart Cover'),
(N'Apple Case & Protection' ,N'SMART COVER IPAD' ,N'Accessory' ,N'Apple Accessory I-PAD Case Smart Cover'),
(N'Apple Case & Protection' ,N'SMART COVER IPAD 8TH GEN' ,N'Accessory' ,N'Apple Accessory I-PAD 8th Case Smart Cover'),
(N'Apple Case & Protection' ,N'SMART COVER IPAD 9TH GEN' ,N'Accessory' ,N'Apple Accessory I-PAD 9th Case Smart Cover'),
(N'Apple Case & Protection' ,N'SMART COVER IPAD MINI 4' ,N'Accessory' ,N'Apple Accessory I-PAD Mini 4 Case Smart Cover'),
(N'Apple Case & Protection' ,N'SMART COVER MINI' ,N'Accessory' ,N'Apple Accessory I-PAD Mini Case Smart Cover'),
(N'Apple Case & Protection' ,N'SMART KEYBOARD' ,N'Accessory' ,N'Apple Accessory I-PAD Keyboard'),
(N'Apple Case & Protection' ,N'SMART KEYBOARD IPAD PRO 10.5' ,N'Accessory' ,N'Apple Accessory I-PAD Keyboard'),
(N'Apple Case & Protection' ,N'SMART KEYBOARD IPAD PRO 11' ,N'Accessory' ,N'Apple Accessory I-PAD Keyboard'),
(N'Apple Case & Protection' ,N'SMART KEYBOARD IPAD PRO 12.9' ,N'Accessory' ,N'Apple Accessory I-PAD Keyboard'),
(N'Apple Case & Protection' ,N'WALLETS' ,N'Accessory' ,N'Apple Accessory I-PAD Keyboard'),
(N'Apple Demo' ,N'DEMO APPLE ACC WATCH' ,N'Demo Accessory' ,N''),
(N'Apple Demo' ,N'DEMO APPLE BTB' ,N'Demo Accessory' ,N''),
(N'Apple Demo' ,N'DEMO APPLE CASE' ,N'Demo Accessory' ,N''),
(N'Apple Demo' ,N'DEMO APPLE CPU' ,N'Demo Accessory' ,N''),
(N'Apple Demo' ,N'DEMO APPLE IPAD' ,N'Demo Accessory' ,N''),
(N'Apple Demo' ,N'DEMO APPLE IPHONE' ,N'Demo Accessory' ,N''),
(N'Apple Demo' ,N'DEMO APPLE IPOD' ,N'Demo Accessory' ,N''),
(N'Apple Demo' ,N'DEMO APPLE WATCH' ,N'Demo Accessory' ,N''),
(N'Apple Demo' ,N'DEMO FOR USE' ,N'Demo Accessory' ,N''),
(N'Apple Service' ,N'ACC SERVICE' ,N'Service' ,N''),
(N'Apple Service' ,N'APPLE SERVICE' ,N'Service' ,N''),
(N'Apple Service' ,N'CENTER SPARE PART' ,N'Service' ,N''),
(N'Apple Service' ,N'CPU' ,N'Service' ,N''),
(N'Apple Service' ,N'EX-ACC' ,N'Service' ,N''),
(N'Apple Service' ,N'EX-IPAD' ,N'Service' ,N''),
(N'Apple Service' ,N'EX-IPHONE' ,N'Service' ,N''),
(N'Apple Service' ,N'EX-WATCH' ,N'Service' ,N''),
(N'Apple Service' ,N'IOS ADHESIVE' ,N'Service' ,N''),
(N'Apple Service' ,N'IOS BATTERY' ,N'Service' ,N''),
(N'Apple Service' ,N'IOS-SUR' ,N'Service' ,N''),
(N'Apple Service' ,N'IPHONE DISPLAY' ,N'Service' ,N''),
(N'Apple Service' ,N'ONLINE' ,N'Service' ,N''),
(N'Apple Service' ,N'PRIVILEGE MEMBER' ,N'Service' ,N''),
(N'Apple Service' ,N'PRODUCT SERVICE' ,N'Service' ,N''),
(N'Apple Service' ,N'REAR SYSTEM' ,N'Service' ,N''),
(N'Apple Service' ,N'SPARE PART' ,N'Service' ,N''),
(N'Apple Watch' ,N'PROMOTION CODE' ,N'Apple Watch' ,N'PROMOTION CODE'),
(N'Apple Watch' ,N'SE (2022) CELLULAR - 2ND GEN' ,N'Apple Watch' ,N'SE (2022) CELLULAR - 2ND GEN'),
(N'Apple Watch' ,N'SE (2022) GPS - 2ND GEN' ,N'Apple Watch' ,N'SE (2022) GPS - 2ND GEN'),
(N'Apple Watch' ,N'SE (2023) CELLULAR - 2ND GEN' ,N'Apple Watch' ,N'SE (2023) CELLULAR - 2ND GEN'),
(N'Apple Watch' ,N'SE (2023) GPS - 2ND GEN' ,N'Apple Watch' ,N'SE (2023) GPS - 2ND GEN'),
(N'Apple Watch' ,N'SE (2024) CELLULAR - 2ND GEN' ,N'Apple Watch' ,N'SE (2024) CELLULAR - 2ND GEN'),
(N'Apple Watch' ,N'SE (2024) GPS - 2ND GEN' ,N'Apple Watch' ,N'SE (2024) GPS - 2ND GEN'),
(N'Apple Watch' ,N'SE 3 (2025) CELLULAR - 3RD GEN' ,N'Apple Watch' ,N'SE 3 (2025) CELLULAR - 3RD GEN'),
(N'Apple Watch' ,N'SE 3 (2025) GPS - 3RD GEN' ,N'Apple Watch' ,N'SE 3 (2025) GPS - 3RD GEN'),
(N'Apple Watch' ,N'SE WATCH NIKE CELLULAR' ,N'Apple Watch' ,N'SE WATCH NIKE CELLULAR'),
(N'Apple Watch' ,N'SE WATCH NIKE CELLULAR (1ST GEN)' ,N'Apple Watch' ,N'SE WATCH NIKE CELLULAR (1ST GEN)'),
(N'Apple Watch' ,N'SE WATCH SPORT CELLULAR' ,N'Apple Watch' ,N'SE WATCH SPORT CELLULAR'),
(N'Apple Watch' ,N'SE WATCH SPORT CELLULAR (1ST GEN)' ,N'Apple Watch' ,N'SE WATCH SPORT CELLULAR (1ST GEN)'),
(N'Apple Watch' ,N'SE WATCH SPORT GPS' ,N'Apple Watch' ,N'SE WATCH SPORT GPS'),
(N'Apple Watch' ,N'SE WATCH SPORT GPS (1ST GEN)' ,N'Apple Watch' ,N'SE WATCH SPORT GPS (1ST GEN)'),
(N'Apple Watch' ,N'SERIES 0 (1ST GEN) WATCH' ,N'Apple Watch' ,N'SERIES 0 (1ST GEN) WATCH'),
(N'Apple Watch' ,N'SERIES 0 (1ST GEN) WATCH EDITION' ,N'Apple Watch' ,N'SERIES 0 (1ST GEN) WATCH EDITION'),
(N'Apple Watch' ,N'SERIES 0 (1ST GEN) WATCH SPORT' ,N'Apple Watch' ,N'SERIES 0 (1ST GEN) WATCH SPORT'),
(N'Apple Watch' ,N'SERIES 1 (2ND GEN) SPORT' ,N'Apple Watch' ,N'SERIES 1 (2ND GEN) SPORT'),
(N'Apple Watch' ,N'SERIES 10 WATCH CELLULAR' ,N'Apple Watch' ,N'SERIES 10 WATCH CELLULAR'),
(N'Apple Watch' ,N'SERIES 10 WATCH SPORT CELLULAR' ,N'Apple Watch' ,N'SERIES 10 WATCH SPORT CELLULAR'),
(N'Apple Watch' ,N'SERIES 10 WATCH SPORT GPS' ,N'Apple Watch' ,N'SERIES 10 WATCH SPORT GPS'),
(N'Apple Watch' ,N'SERIES 11 WATCH CELLULAR' ,N'Apple Watch' ,N'SERIES 11 WATCH CELLULAR'),
(N'Apple Watch' ,N'SERIES 11 WATCH SPORT CELLULAR' ,N'Apple Watch' ,N'SERIES 11 WATCH SPORT CELLULAR'),
(N'Apple Watch' ,N'SERIES 11 WATCH SPORT GPS' ,N'Apple Watch' ,N'SERIES 11 WATCH SPORT GPS'),
(N'Apple Watch' ,N'SERIES 2 (2ND GEN) WATCH' ,N'Apple Watch' ,N'SERIES 2 (2ND GEN) WATCH'),
(N'Apple Watch' ,N'SERIES 2 (2ND GEN) WATCH EDITION' ,N'Apple Watch' ,N'SERIES 2 (2ND GEN) WATCH EDITION'),
(N'Apple Watch' ,N'SERIES 2 (2ND GEN) WATCH SPORT' ,N'Apple Watch' ,N'SERIES 2 (2ND GEN) WATCH SPORT'),
(N'Apple Watch' ,N'SERIES 3 WATCH CELLULAR' ,N'Apple Watch' ,N'SERIES 3 WATCH CELLULAR'),
(N'Apple Watch' ,N'SERIES 3 WATCH EDITION CELLULAR' ,N'Apple Watch' ,N'SERIES 3 WATCH EDITION CELLULAR'),
(N'Apple Watch' ,N'SERIES 3 WATCH NIKE CELLULAR' ,N'Apple Watch' ,N'SERIES 3 WATCH NIKE CELLULAR'),
(N'Apple Watch' ,N'SERIES 3 WATCH SPORT CELLULAR' ,N'Apple Watch' ,N'SERIES 3 WATCH SPORT CELLULAR'),
(N'Apple Watch' ,N'SERIES 3 WATCH SPORT GPS' ,N'Apple Watch' ,N'SERIES 3 WATCH SPORT GPS'),
(N'Apple Watch' ,N'SERIES 4 WATCH CELLULAR' ,N'Apple Watch' ,N'SERIES 4 WATCH CELLULAR'),
(N'Apple Watch' ,N'SERIES 4 WATCH NIKE CELLULAR' ,N'Apple Watch' ,N'SERIES 4 WATCH NIKE CELLULAR'),
(N'Apple Watch' ,N'SERIES 4 WATCH SPORT CELLULAR' ,N'Apple Watch' ,N'SERIES 4 WATCH SPORT CELLULAR'),
(N'Apple Watch' ,N'SERIES 4 WATCH SPORT GPS' ,N'Apple Watch' ,N'SERIES 4 WATCH SPORT GPS'),
(N'Apple Watch' ,N'SERIES 5 WATCH CELLULAR' ,N'Apple Watch' ,N'SERIES 5 WATCH CELLULAR'),
(N'Apple Watch' ,N'SERIES 5 WATCH NIKE CELLULAR' ,N'Apple Watch' ,N'SERIES 5 WATCH NIKE CELLULAR'),
(N'Apple Watch' ,N'SERIES 5 WATCH SPORT CELLULAR' ,N'Apple Watch' ,N'SERIES 5 WATCH SPORT CELLULAR'),
(N'Apple Watch' ,N'SERIES 5 WATCH SPORT GPS' ,N'Apple Watch' ,N'SERIES 5 WATCH SPORT GPS'),
(N'Apple Watch' ,N'SERIES 6 WATCH CELLULAR' ,N'Apple Watch' ,N'SERIES 6 WATCH CELLULAR'),
(N'Apple Watch' ,N'SERIES 6 WATCH NIKE CELLULAR' ,N'Apple Watch' ,N'SERIES 6 WATCH NIKE CELLULAR'),
(N'Apple Watch' ,N'SERIES 6 WATCH SPORT CELLULAR' ,N'Apple Watch' ,N'SERIES 6 WATCH SPORT CELLULAR'),
(N'Apple Watch' ,N'SERIES 6 WATCH SPORT GPS' ,N'Apple Watch' ,N'SERIES 6 WATCH SPORT GPS'),
(N'Apple Watch' ,N'SERIES 7 WATCH CELLULAR' ,N'Apple Watch' ,N'SERIES 7 WATCH CELLULAR'),
(N'Apple Watch' ,N'SERIES 7 WATCH NIKE CELLULAR' ,N'Apple Watch' ,N'SERIES 7 WATCH NIKE CELLULAR'),
(N'Apple Watch' ,N'SERIES 7 WATCH SPORT CELLULAR' ,N'Apple Watch' ,N'SERIES 7 WATCH SPORT CELLULAR'),
(N'Apple Watch' ,N'SERIES 7 WATCH SPORT GPS' ,N'Apple Watch' ,N'SERIES 7 WATCH SPORT GPS'),
(N'Apple Watch' ,N'SERIES 8 WATCH CELLULAR' ,N'Apple Watch' ,N'SERIES 8 WATCH CELLULAR'),
(N'Apple Watch' ,N'SERIES 8 WATCH SPORT CELLULAR' ,N'Apple Watch' ,N'SERIES 8 WATCH SPORT CELLULAR'),
(N'Apple Watch' ,N'SERIES 8 WATCH SPORT GPS' ,N'Apple Watch' ,N'SERIES 8 WATCH SPORT GPS'),
(N'Apple Watch' ,N'SERIES 9 WATCH CELLULAR' ,N'Apple Watch' ,N'SERIES 9 WATCH CELLULAR'),
(N'Apple Watch' ,N'SERIES 9 WATCH SPORT CELLULAR' ,N'Apple Watch' ,N'SERIES 9 WATCH SPORT CELLULAR'),
(N'Apple Watch' ,N'SERIES 9 WATCH SPORT GPS' ,N'Apple Watch' ,N'SERIES 9 WATCH SPORT GPS'),
(N'Apple Watch' ,N'WATCH SPORT' ,N'Apple Watch' ,N'WATCH SPORT'),
(N'Apple Watch' ,N'WATCH ULTRA' ,N'Apple Watch' ,N'WATCH ULTRA'),
(N'Apple Watch' ,N'WATCH ULTRA 2 (2023)' ,N'Apple Watch' ,N'WATCH ULTRA 2 (2023)'),
(N'Apple Watch' ,N'WATCH ULTRA 2 (2024)' ,N'Apple Watch' ,N'WATCH ULTRA 2 (2024)'),
(N'Apple Watch' ,N'WATCH ULTRA 3 (2025)' ,N'Apple Watch' ,N'WATCH ULTRA 3 (2025)'),
(N'Appliance' ,N'HOME APPLIANCE' ,N'Appliance' ,N'HOME APPLIANCE'),
(N'Appliance' ,N'LED TV' ,N'Appliance' ,N'LED TV'),
(N'Appliance' ,N'PROJECTOR' ,N'Appliance' ,N'PROJECTOR'),
(N'Appliance' ,N'REFRIGERATOR' ,N'Appliance' ,N'REFRIGERATOR'),
(N'Appliance' ,N'SMALL APPLIANCES' ,N'Appliance' ,N'SMALL APPLIANCES'),
(N'Appliance' ,N'TV' ,N'Appliance' ,N'TV'),
(N'Appliance' ,N'TV ACCESSORY' ,N'Appliance' ,N'TV ACCESSORY'),
(N'Audio & Visual' ,N'AUDIO' ,N'Audio & Visual' ,N'AUDIO'),
(N'Audio & Visual' ,N'AUDIO PREMIUM' ,N'Audio & Visual' ,N'AUDIO PREMIUM'),
(N'Audio & Visual' ,N'AV ACCESSORIES' ,N'Audio & Visual' ,N'AV ACCESSORIES'),
(N'Audio & Visual' ,N'AV ACCESSORIES PREMIUM' ,N'Audio & Visual' ,N'AV ACCESSORIES PREMIUM'),
(N'Audio & Visual' ,N'FULL HD TV' ,N'Audio & Visual' ,N'FULL HD TV'),
(N'Audio & Visual' ,N'HD TV' ,N'Audio & Visual' ,N'HD TV'),
(N'Audio & Visual' ,N'LED TV' ,N'Audio & Visual' ,N'LED TV'),
(N'Audio & Visual' ,N'LED TV DEMO' ,N'Audio & Visual' ,N'LED TV DEMO'),
(N'Audio & Visual' ,N'NANOCELL TV' ,N'Audio & Visual' ,N'NANOCELL TV'),
(N'Audio & Visual' ,N'NEO QLED TV' ,N'Audio & Visual' ,N'NEO QLED TV'),
(N'Audio & Visual' ,N'OLED TV' ,N'Audio & Visual' ,N'OLED TV'),
(N'Audio & Visual' ,N'PROJECTOR TV' ,N'Audio & Visual' ,N'PROJECTOR TV'),
(N'Audio & Visual' ,N'QLED TV' ,N'Audio & Visual' ,N'QLED TV'),
(N'Audio & Visual' ,N'QNED TV' ,N'Audio & Visual' ,N'QNED TV'),
(N'Audio & Visual' ,N'SERVICE AV' ,N'Audio & Visual' ,N'SERVICE AV'),
(N'Audio & Visual' ,N'UHD TV' ,N'Audio & Visual' ,N'UHD TV'),
(N'Audio & Visual Demo' ,N'HD TV DEMO' ,N'Audio & Visual Demo' ,N'HD TV DEMO'),
(N'Audio & Visual Demo' ,N'LED TV DEMO' ,N'Audio & Visual Demo' ,N'LED TV DEMO'),
(N'Audio & Visual Demo' ,N'NANOCELL TV' ,N'Audio & Visual Demo' ,N'NANOCELL TV'),
(N'Audio & Visual Demo' ,N'QLED TV' ,N'Audio & Visual Demo' ,N'QLED TV'),
(N'Bag' ,N'NULL' ,N'Bag' ,N'NULL'),
(N'Bag' ,N'BACKPACK' ,N'Bag' ,N'BACKPACK'),
(N'Bag' ,N'BAG' ,N'Bag' ,N'BAG'),
(N'Bag' ,N'CARRYBAG' ,N'Bag' ,N'CARRYBAG'),
(N'Bag' ,N'CASING SMARTPHONE' ,N'Bag' ,N'CASING SMARTPHONE'),
(N'Bag' ,N'CASING SMARTPHONE EOL' ,N'Bag' ,N'CASING SMARTPHONE EOL'),
(N'Bag' ,N'CASING-DIGITAL CAMERA' ,N'Bag' ,N'CASING-DIGITAL CAMERA'),
(N'Bag' ,N'CASING-IPAD' ,N'Bag' ,N'CASING-IPAD'),
(N'Bag' ,N'CASING-IPAD AIR 2' ,N'Bag' ,N'CASING-IPAD AIR 2'),
(N'Bag' ,N'CASING-IPAD MINI' ,N'Bag' ,N'CASING-IPAD MINI'),
(N'Bag' ,N'CASING-IPAD MINI2' ,N'Bag' ,N'CASING-IPAD MINI2'),
(N'Bag' ,N'CASING-IPHONE' ,N'Bag' ,N'CASING-IPHONE'),
(N'Bag' ,N'CASING-IPHONE 5C' ,N'Bag' ,N'CASING-IPHONE 5C'),
(N'Bag' ,N'CASING-IPHONE 5S' ,N'Bag' ,N'CASING-IPHONE 5S'),
(N'Bag' ,N'CASING-IPHONE4' ,N'Bag' ,N'CASING-IPHONE4'),
(N'Bag' ,N'CASING-IPOD CLASSIC' ,N'Bag' ,N'CASING-IPOD CLASSIC'),
(N'Bag' ,N'CASING-IPOD NANO' ,N'Bag' ,N'CASING-IPOD NANO'),
(N'Bag' ,N'CASING-IPOD SHUFFLE' ,N'Bag' ,N'CASING-IPOD SHUFFLE'),
(N'Bag' ,N'CASING-IPOD TOUCH' ,N'Bag' ,N'CASING-IPOD TOUCH'),
(N'Bag' ,N'CD BAG' ,N'Bag' ,N'CD BAG'),
(N'Bag' ,N'CD BOX' ,N'Bag' ,N'CD BOX'),
(N'Bag' ,N'CD/DVD BAG' ,N'Bag' ,N'CD/DVD BAG'),
(N'Bag' ,N'DAYBAG' ,N'Bag' ,N'DAYBAG'),
(N'Bag' ,N'DIGITAL CAMERA BAG' ,N'Bag' ,N'DIGITAL CAMERA BAG'),
(N'Bag' ,N'DVD BAG' ,N'Bag' ,N'DVD BAG'),
(N'Bag' ,N'ETC' ,N'Bag' ,N'ETC'),
(N'Bag' ,N'IPAD BAG SLEEVE' ,N'Bag' ,N'IPAD BAG SLEEVE'),
(N'Bag' ,N'IPAD2 CASING' ,N'Bag' ,N'IPAD2 CASING'),
(N'Bag' ,N'IPHONE CASING' ,N'Bag' ,N'IPHONE CASING'),
(N'Bag' ,N'IPOD NANO CASING' ,N'Bag' ,N'IPOD NANO CASING'),
(N'Bag' ,N'IPOD NANO4 CASING' ,N'Bag' ,N'IPOD NANO4 CASING'),
(N'Bag' ,N'IPOD SHUFFLE CASING' ,N'Bag' ,N'IPOD SHUFFLE CASING'),
(N'Bag' ,N'IPOD TOUCH CASING' ,N'Bag' ,N'IPOD TOUCH CASING'),
(N'Bag' ,N'IPOD VIDEO CASING' ,N'Bag' ,N'IPOD VIDEO CASING'),
(N'Bag' ,N'LAPTOP BAG' ,N'Bag' ,N'LAPTOP BAG'),
(N'Bag' ,N'LAPTOP SLEEVE' ,N'Bag' ,N'LAPTOP SLEEVE'),
(N'Bag' ,N'STORAGE BAG' ,N'Bag' ,N'STORAGE BAG'),
(N'Bag' ,N'TOTE BAG' ,N'Bag' ,N'TOTE BAG'),
(N'Banana Sure' ,N'ALL IN ONE' ,N'Banana Sure' ,N'ALL IN ONE'),
(N'Banana Sure' ,N'BNN SURE IPAD' ,N'Banana Sure' ,N'BNN SURE IPAD'),
(N'Banana Sure' ,N'BNN SURE IPHONE' ,N'Banana Sure' ,N'BNN SURE IPHONE'),
(N'Banana Sure' ,N'BNN SURE SMARTPHONE' ,N'Banana Sure' ,N'BNN SURE SMARTPHONE'),
(N'Banana Sure' ,N'COMPUTER ACCESSORIES' ,N'Banana Sure' ,N'COMPUTER ACCESSORIES'),
(N'Banana Sure' ,N'DESKTOP' ,N'Banana Sure' ,N'DESKTOP'),
(N'Banana Sure' ,N'MONITOR' ,N'Banana Sure' ,N'MONITOR'),
(N'Banana Sure' ,N'NETBOOK' ,N'Banana Sure' ,N'NETBOOK'),
(N'Banana Sure' ,N'NOTEBOOK' ,N'Banana Sure' ,N'NOTEBOOK'),
(N'Banana Sure' ,N'PC SET' ,N'Banana Sure' ,N'PC SET'),
(N'Banana Sure' ,N'RAM' ,N'Banana Sure' ,N'RAM'),
(N'Banana Sure' ,N'TOWER' ,N'Banana Sure' ,N'TOWER'),
(N'Bebephone' ,N'BBP ACCESSORY KIT' ,N'Bebephone' ,N'BBP ACCESSORY KIT'),
(N'Bebephone' ,N'BBP ADAPTERS' ,N'Bebephone' ,N'BBP ADAPTERS'),
(N'Bebephone' ,N'BBP BACKPACK' ,N'Bebephone' ,N'BBP BACKPACK'),
(N'Bebephone' ,N'BBP BLUETOOTH HEADSET' ,N'Bebephone' ,N'BBP BLUETOOTH HEADSET'),
(N'Bebephone' ,N'BBP BLUETOOTH SPEAKER' ,N'Bebephone' ,N'BBP BLUETOOTH SPEAKER'),
(N'Bebephone' ,N'BBP CAR CHARGER' ,N'Bebephone' ,N'BBP CAR CHARGER'),
(N'Bebephone' ,N'BBP CAR HOLDER MOBILE AND TABLET' ,N'Bebephone' ,N'BBP CAR HOLDER MOBILE AND TABLET'),
(N'Bebephone' ,N'BBP CASE ACCESSORIES' ,N'Bebephone' ,N'BBP CASE ACCESSORIES'),
(N'Bebephone' ,N'BBP CASE AIRPODS' ,N'Bebephone' ,N'BBP CASE AIRPODS'),
(N'Bebephone' ,N'BBP CASE APPLE PENCIL' ,N'Bebephone' ,N'BBP CASE APPLE PENCIL'),
(N'Bebephone' ,N'BBP CASE APPLE WATCH' ,N'Bebephone' ,N'BBP CASE APPLE WATCH'),
(N'Bebephone' ,N'BBP CASE IPAD' ,N'Bebephone' ,N'BBP CASE IPAD'),
(N'Bebephone' ,N'BBP CASE IPHONE' ,N'Bebephone' ,N'BBP CASE IPHONE'),
(N'Bebephone' ,N'BBP CASE SMARTPHONE' ,N'Bebephone' ,N'BBP CASE SMARTPHONE'),
(N'Bebephone' ,N'BBP CASE TABLET' ,N'Bebephone' ,N'BBP CASE TABLET'),
(N'Bebephone' ,N'BBP EARBUD' ,N'Bebephone' ,N'BBP EARBUD'),
(N'Bebephone' ,N'BBP EARBUD WITH MIC' ,N'Bebephone' ,N'BBP EARBUD WITH MIC'),
(N'Bebephone' ,N'BBP FILM APPLE WATCH' ,N'Bebephone' ,N'BBP FILM APPLE WATCH'),
(N'Bebephone' ,N'BBP FILM IPAD' ,N'Bebephone' ,N'BBP FILM IPAD'),
(N'Bebephone' ,N'BBP FILM IPHONE' ,N'Bebephone' ,N'BBP FILM IPHONE'),
(N'Bebephone' ,N'BBP FILM OTHER' ,N'Bebephone' ,N'BBP FILM OTHER'),
(N'Bebephone' ,N'BBP FILM SMARTPHONE' ,N'Bebephone' ,N'BBP FILM SMARTPHONE'),
(N'Bebephone' ,N'BBP FILM TABLET' ,N'Bebephone' ,N'BBP FILM TABLET'),
(N'Bebephone' ,N'BBP HEADPHONE WIRELESS' ,N'Bebephone' ,N'BBP HEADPHONE WIRELESS'),
(N'Bebephone' ,N'BBP HOBBY & ENTERTAINMENT' ,N'Bebephone' ,N'BBP HOBBY & ENTERTAINMENT'),
(N'Bebephone' ,N'BBP IN EAR' ,N'Bebephone' ,N'BBP IN EAR'),
(N'Bebephone' ,N'BBP IN EAR WIRELESS' ,N'Bebephone' ,N'BBP IN EAR WIRELESS'),
(N'Bebephone' ,N'BBP LAPTOP SLEEVE' ,N'Bebephone' ,N'BBP LAPTOP SLEEVE'),
(N'Bebephone' ,N'BBP LIFESTYLE GADGET' ,N'Bebephone' ,N'BBP LIFESTYLE GADGET'),
(N'Bebephone' ,N'BBP LIFESTYLE GIFT' ,N'Bebephone' ,N'BBP LIFESTYLE GIFT'),
(N'Bebephone' ,N'BBP MAGNETIC MAGSAFE' ,N'Bebephone' ,N'BBP MAGNETIC MAGSAFE'),
(N'Bebephone' ,N'BBP MOBILE USB CABLE' ,N'Bebephone' ,N'BBP MOBILE USB CABLE'),
(N'Bebephone' ,N'BBP NORMAL' ,N'Bebephone' ,N'BBP NORMAL'),
(N'Bebephone' ,N'BBP PLUG' ,N'Bebephone' ,N'BBP PLUG'),
(N'Bebephone' ,N'BBP PORTABLE SPEAKER' ,N'Bebephone' ,N'BBP PORTABLE SPEAKER'),
(N'Bebephone' ,N'BBP PROMOTION' ,N'Bebephone' ,N'BBP PROMOTION'),
(N'Bebephone' ,N'BBP REPAIR PART BATT' ,N'Bebephone' ,N'BBP REPAIR PART BATT'),
(N'Bebephone' ,N'BBP REPAIR PART LCD' ,N'Bebephone' ,N'BBP REPAIR PART LCD'),
(N'Bebephone' ,N'BBP REPAIR PART OTHER' ,N'Bebephone' ,N'BBP REPAIR PART OTHER'),
(N'Bebephone' ,N'BBP REPAIR PART TOUCH SCREEN' ,N'Bebephone' ,N'BBP REPAIR PART TOUCH SCREEN'),
(N'Bebephone' ,N'BBP REPAIR SERVICE' ,N'Bebephone' ,N'BBP REPAIR SERVICE'),
(N'Bebephone' ,N'BBP SELFIE STICK' ,N'Bebephone' ,N'BBP SELFIE STICK'),
(N'Bebephone' ,N'BBP SMARTWATCH' ,N'Bebephone' ,N'BBP SMARTWATCH'),
(N'Bebephone' ,N'BBP STAND MOBILE AND TABLET' ,N'Bebephone' ,N'BBP STAND MOBILE AND TABLET'),
(N'Bebephone' ,N'BBP STYLUS PEN' ,N'Bebephone' ,N'BBP STYLUS PEN'),
(N'Bebephone' ,N'BBP TRUE WIRELESS' ,N'Bebephone' ,N'BBP TRUE WIRELESS'),
(N'Bebephone' ,N'BBP UNIVERSAL ADAPTER' ,N'Bebephone' ,N'BBP UNIVERSAL ADAPTER'),
(N'Bebephone' ,N'BBP USB MOBILE CABLE' ,N'Bebephone' ,N'BBP USB MOBILE CABLE'),
(N'Bebephone' ,N'BBP VIDEO & AUDIO CABLE' ,N'Bebephone' ,N'BBP VIDEO & AUDIO CABLE'),
(N'Bebephone' ,N'BBP WALL CHARGER' ,N'Bebephone' ,N'BBP WALL CHARGER'),
(N'Bebephone' ,N'BBP WIRELESS CHARGER' ,N'Bebephone' ,N'BBP WIRELESS CHARGER'),
(N'BTB Demo' ,N'ADAPTER DEMO' ,N'BTB Demo' ,N'ADAPTER DEMO'),
(N'BTB Demo' ,N'BAG DEMO' ,N'BTB Demo' ,N'BAG DEMO'),
(N'BTB Demo' ,N'BTB DEMO' ,N'BTB Demo' ,N'BTB DEMO'),
(N'BTB Demo' ,N'CAMERA DEMO' ,N'BTB Demo' ,N'CAMERA DEMO'),
(N'BTB Demo' ,N'CAMERA GADGET AND ACCESSORIES DEMO' ,N'BTB Demo' ,N'CAMERA GADGET AND ACCESSORIES DEMO'),
(N'BTB Demo' ,N'CAR DASHCAM DEMO' ,N'BTB Demo' ,N'CAR DASHCAM DEMO'),
(N'BTB Demo' ,N'CARD READER USB HUB DEMO' ,N'BTB Demo' ,N'CARD READER USB HUB DEMO'),
(N'BTB Demo' ,N'CASE CLUB DEMO' ,N'BTB Demo' ,N'CASE CLUB DEMO'),
(N'BTB Demo' ,N'CASE DEMO' ,N'BTB Demo' ,N'CASE DEMO'),
(N'BTB Demo' ,N'CONSOLE AND GAMING GADGET DEMO' ,N'BTB Demo' ,N'CONSOLE AND GAMING GADGET DEMO'),
(N'BTB Demo' ,N'ELECTRIC SCOOTER AND BICYCLE DEMO' ,N'BTB Demo' ,N'ELECTRIC SCOOTER AND BICYCLE DEMO'),
(N'BTB Demo' ,N'EXTERNAL HARDDRIVE DEMO' ,N'BTB Demo' ,N'EXTERNAL HARDDRIVE DEMO'),
(N'BTB Demo' ,N'FILM SMARTPHONE' ,N'BTB Demo' ,N'FILM SMARTPHONE'),
(N'BTB Demo' ,N'FLASH DRIVE DEMO' ,N'BTB Demo' ,N'FLASH DRIVE DEMO'),
(N'BTB Demo' ,N'GADGET DEMO' ,N'BTB Demo' ,N'GADGET DEMO'),
(N'BTB Demo' ,N'GAMING GEAR DEMO' ,N'BTB Demo' ,N'GAMING GEAR DEMO'),
(N'BTB Demo' ,N'HEADPHONE DEMO' ,N'BTB Demo' ,N'HEADPHONE DEMO'),
(N'BTB Demo' ,N'HEALTH & SPORT DEMO' ,N'BTB Demo' ,N'HEALTH & SPORT DEMO'),
(N'BTB Demo' ,N'HEALTH DEMO' ,N'BTB Demo' ,N'HEALTH DEMO'),
(N'BTB Demo' ,N'HEALTH&SPORT DEMO' ,N'BTB Demo' ,N'HEALTH&SPORT DEMO'),
(N'BTB Demo' ,N'HOME APPLIANCE DEMO' ,N'BTB Demo' ,N'HOME APPLIANCE DEMO'),
(N'BTB Demo' ,N'HOME AUTOMATION DEMO' ,N'BTB Demo' ,N'HOME AUTOMATION DEMO'),
(N'BTB Demo' ,N'HUAWEI HOME AUTOMATION DEMO' ,N'BTB Demo' ,N'HUAWEI HOME AUTOMATION DEMO'),
(N'BTB Demo' ,N'KEYBOARD DEMO' ,N'BTB Demo' ,N'KEYBOARD DEMO'),
(N'BTB Demo' ,N'LIFESTYLE GIFT' ,N'BTB Demo' ,N'LIFESTYLE GIFT'),
(N'BTB Demo' ,N'MOBILE AND TABLET ACCESSORY DEMO' ,N'BTB Demo' ,N'MOBILE AND TABLET ACCESSORY DEMO'),
(N'BTB Demo' ,N'MOBILE CABLE DEMO' ,N'BTB Demo' ,N'MOBILE CABLE DEMO'),
(N'BTB Demo' ,N'MOUSE & KEYBOARD DEMO' ,N'BTB Demo' ,N'MOUSE & KEYBOARD DEMO'),
(N'BTB Demo' ,N'MOUSE DEMO' ,N'BTB Demo' ,N'MOUSE DEMO'),
(N'BTB Demo' ,N'MOUSE PAD DEMO' ,N'BTB Demo' ,N'MOUSE PAD DEMO'),
(N'BTB Demo' ,N'NETWORK DEMO' ,N'BTB Demo' ,N'NETWORK DEMO'),
(N'BTB Demo' ,N'OUTDOOR ACTIVITIES DEMO' ,N'BTB Demo' ,N'OUTDOOR ACTIVITIES DEMO'),
(N'BTB Demo' ,N'PC SPEAKER DEMO' ,N'BTB Demo' ,N'PC SPEAKER DEMO'),
(N'BTB Demo' ,N'PORTABLE SPEAKER' ,N'BTB Demo' ,N'PORTABLE SPEAKER'),
(N'BTB Demo' ,N'POWER BANK DEMO' ,N'BTB Demo' ,N'POWER BANK DEMO'),
(N'BTB Demo' ,N'PRINTER DEMO' ,N'BTB Demo' ,N'PRINTER DEMO'),
(N'BTB Demo' ,N'PROJECTOR DEMO' ,N'BTB Demo' ,N'PROJECTOR DEMO'),
(N'BTB Demo' ,N'REALME DEMO' ,N'BTB Demo' ,N'REALME DEMO'),
(N'BTB Demo' ,N'SECURITY DEMO' ,N'BTB Demo' ,N'SECURITY DEMO'),
(N'BTB Demo' ,N'SMALL APPLIANCES DEMO' ,N'BTB Demo' ,N'SMALL APPLIANCES DEMO'),
(N'BTB Demo' ,N'SMART LIVING DEMO' ,N'BTB Demo' ,N'SMART LIVING DEMO'),
(N'BTB Demo' ,N'SMARTWATCH DEMO' ,N'BTB Demo' ,N'SMARTWATCH DEMO'),
(N'BTB Demo' ,N'SOFTWARE DEMO' ,N'BTB Demo' ,N'SOFTWARE DEMO'),
(N'BTB Demo' ,N'SPEAKER DEMO' ,N'BTB Demo' ,N'SPEAKER DEMO'),
(N'BTB Demo' ,N'STAND AND ARM DEMO' ,N'BTB Demo' ,N'STAND AND ARM DEMO'),
(N'BTB Demo' ,N'STAND MOBILE AND TABLET DEMO' ,N'BTB Demo' ,N'STAND MOBILE AND TABLET DEMO'),
(N'BTB Demo' ,N'STREAMING DEMO' ,N'BTB Demo' ,N'STREAMING DEMO'),
(N'BTB Demo' ,N'STREAMING MICROPHONE DEMO' ,N'BTB Demo' ,N'STREAMING MICROPHONE DEMO'),
(N'BTB Demo' ,N'STYLUS DEMO' ,N'BTB Demo' ,N'STYLUS DEMO'),
(N'BTB Demo' ,N'TECHGIFT DEMO' ,N'BTB Demo' ,N'TECHGIFT DEMO'),
(N'BTB Demo' ,N'TOYS DEMO' ,N'BTB Demo' ,N'TOYS DEMO'),
(N'BTB Demo' ,N'UNIVERSAL ADAPTER DEMO' ,N'BTB Demo' ,N'UNIVERSAL ADAPTER DEMO'),
(N'BTB Demo' ,N'UPS DEMO' ,N'BTB Demo' ,N'UPS DEMO'),
(N'BTB Demo' ,N'VIDEO CONFERENCE DEMO' ,N'BTB Demo' ,N'VIDEO CONFERENCE DEMO'),
(N'BTB Demo' ,N'XIAOMI DEMO' ,N'BTB Demo' ,N'XIAOMI DEMO'),
(N'Camera' ,N'NULL' ,N'Camera' ,N'NULL'),
(N'Camera' ,N'BATTERY' ,N'Camera' ,N'BATTERY'),
(N'Camera' ,N'CAMERA' ,N'Camera' ,N'CAMERA'),
(N'Camera' ,N'CAMERA ACCESSORIES' ,N'Camera' ,N'CAMERA ACCESSORIES'),
(N'Camera' ,N'COMPACT CAMERA' ,N'Camera' ,N'COMPACT CAMERA'),
(N'Camera' ,N'DC ACCESSORIES' ,N'Camera' ,N'DC ACCESSORIES'),
(N'Camera' ,N'DIGITAL' ,N'Camera' ,N'DIGITAL'),
(N'Camera' ,N'DIGITAL PHOTO FLAME' ,N'Camera' ,N'DIGITAL PHOTO FLAME'),
(N'Camera' ,N'DSC [DIGITAL STILL CAMERA]' ,N'Camera' ,N'DSC [DIGITAL STILL CAMERA]'),
(N'Camera' ,N'DSLR CAMERA' ,N'Camera' ,N'DSLR CAMERA'),
(N'Camera' ,N'DVC [DIGITAL VIDEO CAMERA]' ,N'Camera' ,N'DVC [DIGITAL VIDEO CAMERA]'),
(N'Camera' ,N'ETC' ,N'Camera' ,N'ETC'),
(N'Camera' ,N'FLASH' ,N'Camera' ,N'FLASH'),
(N'Camera' ,N'LENS' ,N'Camera' ,N'LENS'),
(N'Camera' ,N'LENS & LENS ACCESSORIES' ,N'Camera' ,N'LENS & LENS ACCESSORIES'),
(N'Camera' ,N'MICROPHONE' ,N'Camera' ,N'MICROPHONE'),
(N'Camera' ,N'MIRRORLESS CAMERA' ,N'Camera' ,N'MIRRORLESS CAMERA'),
(N'Camera' ,N'STRAP' ,N'Camera' ,N'STRAP'),
(N'Camera' ,N'TRIPOD' ,N'Camera' ,N'TRIPOD'),
(N'Camera' ,N'VIDEO CAMERA' ,N'Camera' ,N'VIDEO CAMERA'),
(N'Camera Gadget and Accessories' ,N'CAMERA ACCESSORIES' ,N'Camera Gadget' ,N'CAMERA ACCESSORIES'),
(N'Camera Gadget and Accessories' ,N'TRIPOD' ,N'Camera Gadget' ,N'TRIPOD'),
(N'Camera Gadget and Accessories' ,N'VIDEO CAMERA' ,N'Camera Gadget' ,N'VIDEO CAMERA'),
(N'Case Club' ,N'ARTWORK' ,N'Case Club' ,N'ARTWORK'),
(N'Case Club' ,N'CC ACCESSORIES' ,N'Case Club' ,N'CC ACCESSORIES'),
(N'Case Club' ,N'CC AIRPODS CASE' ,N'Case Club' ,N'CC AIRPODS CASE'),
(N'Case Club' ,N'CC FILM IPHONE' ,N'Case Club' ,N'CC FILM IPHONE'),
(N'Case Club' ,N'CC GIFT' ,N'Case Club' ,N'CC GIFT'),
(N'Case Club' ,N'CC IP TOYS' ,N'Case Club' ,N'CC IP TOYS'),
(N'Case Club' ,N'CC IPAD CASE' ,N'Case Club' ,N'CC IPAD CASE'),
(N'Case Club' ,N'CC IPHONE CASE' ,N'Case Club' ,N'CC IPHONE CASE'),
(N'Case Club' ,N'CC POWER BANK' ,N'Case Club' ,N'CC POWER BANK'),
(N'Case Club' ,N'CC SMARTPHONE CASE' ,N'Case Club' ,N'CC SMARTPHONE CASE'),
(N'Cases' ,N'BEBE PHONE' ,N'Cases' ,N'BEBE PHONE'),
(N'Cases' ,N'CASE ACCESSORIES' ,N'Cases' ,N'CASE ACCESSORIES'),
(N'Cases' ,N'CASE AIRPODS' ,N'Cases' ,N'CASE AIRPODS'),
(N'Cases' ,N'CASE AIRTAG' ,N'Cases' ,N'CASE AIRTAG'),
(N'Cases' ,N'CASE APPLE PENCIL' ,N'Cases' ,N'CASE APPLE PENCIL'),
(N'Cases' ,N'CASE APPLE WATCH' ,N'Cases' ,N'CASE APPLE WATCH'),
(N'Cases' ,N'CASE IPAD' ,N'Cases' ,N'CASE IPAD'),
(N'Cases' ,N'CASE IPAD AIR' ,N'Cases' ,N'CASE IPAD AIR'),
(N'Cases' ,N'CASE IPAD MINI' ,N'Cases' ,N'CASE IPAD MINI'),
(N'Cases' ,N'CASE IPAD PRO' ,N'Cases' ,N'CASE IPAD PRO'),
(N'Cases' ,N'CASE IPHONE' ,N'Cases' ,N'CASE IPHONE'),
(N'Cases' ,N'CASE IPOD' ,N'Cases' ,N'CASE IPOD'),
(N'Cases' ,N'CASE MACBOOK' ,N'Cases' ,N'CASE MACBOOK'),
(N'Cases' ,N'CASE SMARTPHONE' ,N'Cases' ,N'CASE SMARTPHONE'),
(N'Cases' ,N'DEMO' ,N'Cases' ,N'DEMO'),
(N'Cases' ,N'LEGACY' ,N'Cases' ,N'LEGACY'),
(N'Computer Cases' ,N'NULL' ,N'Computer Cases' ,N'NULL'),
(N'Computer Cases' ,N'ACC DIY' ,N'Computer Cases' ,N'ACC DIY'),
(N'Computer Cases' ,N'CASE' ,N'Computer Cases' ,N'CASE'),
(N'Computer Cases' ,N'CASE<900' ,N'Computer Cases' ,N'CASE<900'),
(N'Computer Cases' ,N'CASE>2000' ,N'Computer Cases' ,N'CASE>2000'),
(N'Computer Cases' ,N'CASE>900' ,N'Computer Cases' ,N'CASE>900'),
(N'Computer Cases' ,N'COMPUTER CASES' ,N'Computer Cases' ,N'COMPUTER CASES'),
(N'Computer Cases' ,N'COMPUTER CASES & POWER SUPPLY' ,N'Computer Cases' ,N'COMPUTER CASES & POWER SUPPLY'),
(N'Computer Cases' ,N'COMPUTER CASES ACCESSORY' ,N'Computer Cases' ,N'COMPUTER CASES ACCESSORY'),
(N'Computer Cases' ,N'COMPUTER SET' ,N'Computer Cases' ,N'COMPUTER SET'),
(N'Computer Cases' ,N'ETC' ,N'Computer Cases' ,N'ETC'),
(N'Computer Cases' ,N'HDD ENCLOSURE' ,N'Computer Cases' ,N'HDD ENCLOSURE'),
(N'Computer Cases' ,N'POWER SUPPLY' ,N'Computer Cases' ,N'POWER SUPPLY'),
(N'Computer Cases' ,N'POWERSUPPLY' ,N'Computer Cases' ,N'POWERSUPPLY'),
(N'Computer Cases' ,N'UPS' ,N'Computer Cases' ,N'UPS'),
(N'Console and Gaming Gadget' ,N'AR / XR GLASSES' ,N'Console and Gaming Gadget' ,N'AR / XR GLASSES'),
(N'Console and Gaming Gadget' ,N'ARCADE AND ACCESSORIES' ,N'Console and Gaming Gadget' ,N'ARCADE AND ACCESSORIES'),
(N'Console and Gaming Gadget' ,N'CONSOLE DEVICE' ,N'Console and Gaming Gadget' ,N'CONSOLE DEVICE'),
(N'Console and Gaming Gadget' ,N'CONSOLE DEVICE ACCESSORIES' ,N'Console and Gaming Gadget' ,N'CONSOLE DEVICE ACCESSORIES'),
(N'Console and Gaming Gadget' ,N'GAMES' ,N'Console and Gaming Gadget' ,N'GAMES'),
(N'Console and Gaming Gadget' ,N'GAMES FOR CONSOLE' ,N'Console and Gaming Gadget' ,N'GAMES FOR CONSOLE'),
(N'Console and Gaming Gadget' ,N'GAMING CONTROLLER FOR MOBLIE' ,N'Console and Gaming Gadget' ,N'GAMING CONTROLLER FOR MOBLIE'),
(N'Console and Gaming Gadget' ,N'GAMING FURNITURES' ,N'Console and Gaming Gadget' ,N'GAMING FURNITURES'),
(N'Console and Gaming Gadget' ,N'GAMING GEAR ACCESSORIES CONSOLE' ,N'Console and Gaming Gadget' ,N'GAMING GEAR ACCESSORIES CONSOLE'),
(N'Console and Gaming Gadget' ,N'GAMING VRS' ,N'Console and Gaming Gadget' ,N'GAMING VRS'),
(N'Console and Gaming Gadget' ,N'MOBILE GAMING AND ACC.' ,N'Console and Gaming Gadget' ,N'MOBILE GAMING AND ACC.'),
(N'Console and Gaming Gadget' ,N'SIMULATORS' ,N'Console and Gaming Gadget' ,N'SIMULATORS'),
(N'Cooling System' ,N'COOLANT' ,N'Cooling System' ,N'COOLANT'),
(N'Cooling System' ,N'COOLER' ,N'Cooling System' ,N'COOLER'),
(N'Cooling System' ,N'COOLING SYSTEM ACCESSORIES' ,N'Cooling System' ,N'COOLING SYSTEM ACCESSORIES'),
(N'Cooling System' ,N'CPU AIR COOLING' ,N'Cooling System' ,N'CPU AIR COOLING'),
(N'Cooling System' ,N'CPU LIQUID COOLING' ,N'Cooling System' ,N'CPU LIQUID COOLING'),
(N'Cooling System' ,N'FANS' ,N'Cooling System' ,N'FANS'),
(N'Cooling System' ,N'HEAT SINK' ,N'Cooling System' ,N'HEAT SINK'),
(N'Cooling System' ,N'SILICONE' ,N'Cooling System' ,N'SILICONE'),
(N'CPU' ,N'NULL' ,N'CPU' ,N'NULL'),
(N'CPU' ,N'AMD COMBO PACK' ,N'CPU' ,N'AMD COMBO PACK'),
(N'CPU' ,N'BOX' ,N'CPU' ,N'BOX'),
(N'CPU' ,N'CPU ACCESSORY' ,N'CPU' ,N'CPU ACCESSORY'),
(N'CPU' ,N'CPU COOLER' ,N'CPU' ,N'CPU COOLER'),
(N'CPU' ,N'CPU LEGACY' ,N'CPU' ,N'CPU LEGACY'),
(N'CPU' ,N'CPU LGA 1700' ,N'CPU' ,N'CPU LGA 1700'),
(N'CPU' ,N'CPU SOCKET AMD AM3+' ,N'CPU' ,N'CPU SOCKET AMD AM3+'),
(N'CPU' ,N'CPU SOCKET AMD AM4' ,N'CPU' ,N'CPU SOCKET AMD AM4'),
(N'CPU' ,N'CPU SOCKET AMD AM5' ,N'CPU' ,N'CPU SOCKET AMD AM5'),
(N'CPU' ,N'CPU SOCKET AMD FM2' ,N'CPU' ,N'CPU SOCKET AMD FM2'),
(N'CPU' ,N'CPU SOCKET AMD FM2+' ,N'CPU' ,N'CPU SOCKET AMD FM2+'),
(N'CPU' ,N'CPU SOCKET AMD STRX4' ,N'CPU' ,N'CPU SOCKET AMD STRX4'),
(N'CPU' ,N'CPU SOCKET AMD SWRX8' ,N'CPU' ,N'CPU SOCKET AMD SWRX8'),
(N'CPU' ,N'CPU SOCKET AMD TRX50' ,N'CPU' ,N'CPU SOCKET AMD TRX50'),
(N'CPU' ,N'CPU SOCKET LGA-1150' ,N'CPU' ,N'CPU SOCKET LGA-1150'),
(N'CPU' ,N'CPU SOCKET LGA-1151' ,N'CPU' ,N'CPU SOCKET LGA-1151'),
(N'CPU' ,N'CPU SOCKET LGA-1155' ,N'CPU' ,N'CPU SOCKET LGA-1155'),
(N'CPU' ,N'CPU SOCKET LGA-1200' ,N'CPU' ,N'CPU SOCKET LGA-1200'),
(N'CPU' ,N'CPU SOCKET LGA-1700' ,N'CPU' ,N'CPU SOCKET LGA-1700'),
(N'CPU' ,N'CPU SOCKET LGA-1851' ,N'CPU' ,N'CPU SOCKET LGA-1851'),
(N'CPU' ,N'CPU SOCKET LGA-2011' ,N'CPU' ,N'CPU SOCKET LGA-2011'),
(N'CPU' ,N'CPU SOCKET LGA-2066' ,N'CPU' ,N'CPU SOCKET LGA-2066'),
(N'CPU' ,N'ETC' ,N'CPU' ,N'ETC'),
(N'CPU' ,N'SOCKET LGA-1151' ,N'CPU' ,N'SOCKET LGA-1151'),
(N'CPU' ,N'TRAY' ,N'CPU' ,N'TRAY'),
(N'Demo FS - Apple' ,N'DEMO SALE APPLE ACC WATCH' ,N'Demo FS - Apple' ,N'DEMO SALE APPLE ACC WATCH'),
(N'Demo FS - Apple' ,N'DEMO SALE APPLE BTB' ,N'Demo FS - Apple' ,N'DEMO SALE APPLE BTB'),
(N'Demo FS - Apple' ,N'DEMO SALE APPLE CPU' ,N'Demo FS - Apple' ,N'DEMO SALE APPLE CPU'),
(N'Demo FS - Apple' ,N'DEMO SALE APPLE ETC' ,N'Demo FS - Apple' ,N'DEMO SALE APPLE ETC'),
(N'Demo FS - Apple' ,N'DEMO SALE APPLE IPAD' ,N'Demo FS - Apple' ,N'DEMO SALE APPLE IPAD'),
(N'Demo FS - Apple' ,N'DEMO SALE APPLE IPHONE' ,N'Demo FS - Apple' ,N'DEMO SALE APPLE IPHONE'),
(N'Demo FS - Apple' ,N'DEMO SALE APPLE IPOD' ,N'Demo FS - Apple' ,N'DEMO SALE APPLE IPOD'),
(N'Demo FS - Apple' ,N'DEMO SALE APPLE WATCH' ,N'Demo FS - Apple' ,N'DEMO SALE APPLE WATCH'),
(N'Demo FS - Audio & Visual' ,N'DEMO FS AUDIO & VISUAL' ,N'Demo FS - Audio & Visual' ,N'DEMO FS AUDIO & VISUAL'),
(N'Demo FS - BTB' ,N'DEMO GAMING GEAR FOR SALE' ,N'Demo FS - BTB' ,N'DEMO GAMING GEAR FOR SALE'),
(N'Demo FS - BTB' ,N'DEMO HDD EXT FOR SALE' ,N'Demo FS - BTB' ,N'DEMO HDD EXT FOR SALE'),
(N'Demo FS - BTB' ,N'DEMO HEADPHONE FOR SALE' ,N'Demo FS - BTB' ,N'DEMO HEADPHONE FOR SALE'),
(N'Demo FS - BTB' ,N'DEMO PRINTER FOR SALE' ,N'Demo FS - BTB' ,N'DEMO PRINTER FOR SALE'),
(N'Demo FS - BTB' ,N'DEMO PROJECTOR FOR SALE' ,N'Demo FS - BTB' ,N'DEMO PROJECTOR FOR SALE'),
(N'Demo FS - BTB' ,N'DEMO SMARTWATCH FOR SALE' ,N'Demo FS - BTB' ,N'DEMO SMARTWATCH FOR SALE'),
(N'Demo FS - BTB' ,N'DEMO SPEAKER FOR SALE' ,N'Demo FS - BTB' ,N'DEMO SPEAKER FOR SALE'),
(N'Demo FS - BTB' ,N'HEADPHONE WIRE' ,N'Demo FS - BTB' ,N'HEADPHONE WIRE'),
(N'Demo FS - BTB' ,N'PORTABLE SPEAKER' ,N'Demo FS - BTB' ,N'PORTABLE SPEAKER'),
(N'Demo FS - Gaming Gear' ,N'DEMO GAMING GEAR FOR SALE' ,N'Demo FS - Gaming Gear' ,N'DEMO GAMING GEAR FOR SALE'),
(N'Demo FS - Headphone' ,N'BLUETOOTH HEADPHONE' ,N'Demo FS - Headphone' ,N'BLUETOOTH HEADPHONE'),
(N'Demo FS - Headphone' ,N'DEMO FS HEADPHONE' ,N'Demo FS - Headphone' ,N'DEMO FS HEADPHONE'),
(N'Demo FS - Headphone' ,N'HEADPHONE WIRE' ,N'Demo FS - Headphone' ,N'HEADPHONE WIRE'),
(N'Demo FS - Home Appliance' ,N'DEMO FS HOME APPLIANCE' ,N'Demo FS - Home Appliance' ,N'DEMO FS HOME APPLIANCE'),
(N'Demo FS - Home Appliance' ,N'STIEBEL' ,N'Demo FS - Home Appliance' ,N'STIEBEL'),
(N'Demo FS - Home Appliance' ,N'TOSHIBA' ,N'Demo FS - Home Appliance' ,N'TOSHIBA'),
(N'Demo FS - Notebook' ,N'DEMO FS - NOTEBOOK' ,N'Notebook' ,N'Standard Notebook'),
(N'Demo FS - Printer' ,N'DEMO FS MULTIFUNCTION INKJET PRINTER' ,N'Demo FS - Printer' ,N'DEMO FS MULTIFUNCTION INKJET PRINTER'),
(N'Demo FS - Printer' ,N'PHOTO PRINTER' ,N'Demo FS - Printer' ,N'PHOTO PRINTER'),
(N'Demo FS - Small Appliance' ,N'D7@ CAVALLINI เครื่องดูดฝุ่น 14W   (EKON)' ,N'Demo FS - Small Appliance' ,N'D7@ CAVALLINI เครื่องดูดฝุ่น 14W   (EKON)'),
(N'Demo FS - Small Appliance' ,N'D7@ GAABOR เครื่องดูดฝุ่น (VCL2E-BK1A)' ,N'Demo FS - Small Appliance' ,N'D7@ GAABOR เครื่องดูดฝุ่น (VCL2E-BK1A)'),
(N'Demo FS - Small Appliance' ,N'D7@ GAABOR หม้อทอดไร้น้ำมัน (AF65M-BK1A)' ,N'Demo FS - Small Appliance' ,N'D7@ GAABOR หม้อทอดไร้น้ำมัน (AF65M-BK1A)'),
(N'Demo FS - Small Appliance' ,N'DEMO FS SMALL APPLIANCE' ,N'Demo FS - Small Appliance' ,N'DEMO FS SMALL APPLIANCE'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE ACER' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE ACER'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE AIS' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE AIS'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE ASUS' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE ASUS'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE BLACKBERRY' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE BLACKBERRY'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE CHERRY' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE CHERRY'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE DTAC' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE DTAC'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE HONOR' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE HONOR'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE HTC' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE HTC'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE HUAWEI' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE HUAWEI'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE I-MOBILE' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE I-MOBILE'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE INFINIX' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE INFINIX'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE IQOO' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE IQOO'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE KINGKONG' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE KINGKONG'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE LENOVO' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE LENOVO'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE MICROSOFT' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE MICROSOFT'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE MOTOROLA' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE MOTOROLA'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE NOKIA' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE NOKIA'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE OPPO' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE OPPO'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE REALME' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE REALME'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE SAMSUNG' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE SAMSUNG'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE SONY' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE SONY'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE TCL' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE TCL'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE TECNO' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE TECNO'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE TRUE' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE TRUE'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE TRUEMOVE' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE TRUEMOVE'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE VIVO' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE VIVO'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE WIKO' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE WIKO'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE XIAOMI' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE XIAOMI'),
(N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE ZTE' ,N'Demo FS - Smartphone' ,N'DEMO FS SMARTPHONE ZTE'),
(N'Demo FS - Speaker' ,N'DEMO FS PC SPEAKER' ,N'Demo FS - Speaker' ,N'DEMO FS PC SPEAKER'),
(N'Demo FS - Speaker' ,N'DEMO FS PORTABLE SPEAKER' ,N'Demo FS - Speaker' ,N'DEMO FS PORTABLE SPEAKER'),
(N'Demo FS - Tablet' ,N'DEMO FS TABLET ACC FOR SALE' ,N'Demo FS - Tablet' ,N'DEMO FS TABLET ACC FOR SALE'),
(N'Demo FS - Tablet' ,N'HEADPHONE WIRE' ,N'Demo FS - Tablet' ,N'HEADPHONE WIRE'),
(N'Demo FS - Tablet' ,N'LENOVO TABLET' ,N'Demo FS - Tablet' ,N'LENOVO TABLET'),
(N'Demo FS - Tablet' ,N'MICROSOFT TABLET' ,N'Demo FS - Tablet' ,N'MICROSOFT TABLET'),
(N'Demo FS - Tablet' ,N'TABLET' ,N'Demo FS - Tablet' ,N'TABLET'),
(N'Desktop' ,N'NULL' ,N'Desktop' ,N'NULL'),
(N'Desktop' ,N'ALL-IN-ONE' ,N'Desktop' ,N'ALL-IN-ONE'),
(N'Desktop' ,N'AMD' ,N'Desktop' ,N'AMD'),
(N'Desktop' ,N'BAREBONE' ,N'Desktop' ,N'BAREBONE'),
(N'Desktop' ,N'DESKTOP' ,N'Desktop' ,N'DESKTOP'),
(N'Desktop' ,N'ETC' ,N'Desktop' ,N'ETC'),
(N'Desktop' ,N'GAMING DESKTOP' ,N'Desktop' ,N'GAMING DESKTOP'),
(N'Desktop' ,N'HP' ,N'Desktop' ,N'HP'),
(N'Desktop' ,N'INTEL' ,N'Desktop' ,N'INTEL'),
(N'Desktop' ,N'LEGACY' ,N'Desktop' ,N'LEGACY'),
(N'Desktop' ,N'MINI DESKTOP' ,N'Desktop' ,N'MINI DESKTOP'),
(N'Desktop' ,N'MINI PC' ,N'Desktop' ,N'MINI PC'),
(N'Desktop' ,N'PROMOTION' ,N'Desktop' ,N'PROMOTION'),
(N'Desktop' ,N'SERVER' ,N'Desktop' ,N'SERVER'),
(N'Desktop' ,N'TOWER' ,N'Desktop' ,N'TOWER'),
(N'Desktop' ,N'XXX' ,N'Desktop' ,N'XXX'),
(N'DIY Demo' ,N'COMPUTER CASE DEMO' ,N'DIY Demo' ,N'COMPUTER CASE DEMO'),
(N'DIY Demo' ,N'CPU DEMO' ,N'DIY Demo' ,N'CPU DEMO'),
(N'DIY Demo' ,N'DESKTOP DEMO' ,N'DIY Demo' ,N'DESKTOP DEMO'),
(N'DIY Demo' ,N'EXTERNAL HARDDRIVE DEMO' ,N'DIY Demo' ,N'EXTERNAL HARDDRIVE DEMO'),
(N'DIY Demo' ,N'GRAPHIC CARD DEMO' ,N'DIY Demo' ,N'GRAPHIC CARD DEMO'),
(N'DIY Demo' ,N'MAINBOARD DEMO' ,N'DIY Demo' ,N'MAINBOARD DEMO'),
(N'DIY Demo' ,N'MONITOR DEMO' ,N'DIY Demo' ,N'MONITOR DEMO'),
(N'DIY Demo' ,N'POWER SUPPLY DEMO' ,N'DIY Demo' ,N'POWER SUPPLY DEMO'),
(N'DIY Demo' ,N'RAM DEMO' ,N'DIY Demo' ,N'RAM DEMO'),
(N'DIY Demo' ,N'SOLID STATE DRIVE DEMO' ,N'DIY Demo' ,N'SOLID STATE DRIVE DEMO'),
(N'Electric Scooter and Bicycle' ,N'CAR DASHCAM' ,N'Electric Scooter and Bicycle' ,N'CAR DASHCAM'),
(N'External Harddrive' ,N'1TB' ,N'External Harddrive' ,N'1TB'),
(N'External Harddrive' ,N'2.5 INCHES' ,N'External Harddrive' ,N'2.5 INCHES'),
(N'External Harddrive' ,N'2TB' ,N'External Harddrive' ,N'2TB'),
(N'External Harddrive' ,N'3.5 INCHES' ,N'External Harddrive' ,N'3.5 INCHES'),
(N'External Harddrive' ,N'3TB' ,N'External Harddrive' ,N'3TB'),
(N'External Harddrive' ,N'4TB' ,N'External Harddrive' ,N'4TB'),
(N'External Harddrive' ,N'500GB' ,N'External Harddrive' ,N'500GB'),
(N'External Harddrive' ,N'6TB' ,N'External Harddrive' ,N'6TB'),
(N'External Harddrive' ,N'DEMO' ,N'External Harddrive' ,N'DEMO'),
(N'External Harddrive' ,N'DEMO EXTERNAL HARDDRIVE' ,N'External Harddrive' ,N'DEMO EXTERNAL HARDDRIVE'),
(N'External Harddrive' ,N'HDD DOCKING STATION' ,N'External Harddrive' ,N'HDD DOCKING STATION'),
(N'External Harddrive' ,N'MEDIA PLAYER' ,N'External Harddrive' ,N'MEDIA PLAYER'),
(N'External Harddrive' ,N'SOLID STATE DRIVE EXTERNAL (SSD)' ,N'External Harddrive' ,N'SOLID STATE DRIVE EXTERNAL (SSD)'),
(N'External Harddrive' ,N'SSD EXTERNAL' ,N'External Harddrive' ,N'SSD EXTERNAL'),
(N'External Harddrive' ,N'THUNDERBOLT' ,N'External Harddrive' ,N'THUNDERBOLT'),
(N'External Harddrive' ,N'WIRELESS & CLOUD' ,N'External Harddrive' ,N'WIRELESS & CLOUD'),
(N'Film for Computer' ,N'FILM MACBOOK' ,N'Film for Computer' ,N'FILM MACBOOK'),
(N'Film for Computer' ,N'FILM NOTEBOOK' ,N'Film for Computer' ,N'FILM NOTEBOOK'),
(N'Film for Computer' ,N'SILICONE KEYBOARD' ,N'Film for Computer' ,N'SILICONE KEYBOARD'),
(N'Film for Mobile and Tablet' ,N'0' ,N'Film for Mobile and Tablet' ,N'0'),
(N'Film for Mobile and Tablet' ,N'BEBE PHONE' ,N'Film for Mobile and Tablet' ,N'BEBE PHONE'),
(N'Film for Mobile and Tablet' ,N'CASING MAC' ,N'Film for Mobile and Tablet' ,N'CASING MAC'),
(N'Film for Mobile and Tablet' ,N'FILM APPLE WATCH' ,N'Film for Mobile and Tablet' ,N'FILM APPLE WATCH'),
(N'Film for Mobile and Tablet' ,N'FILM IMAC' ,N'Film for Mobile and Tablet' ,N'FILM IMAC'),
(N'Film for Mobile and Tablet' ,N'FILM IPAD' ,N'Film for Mobile and Tablet' ,N'FILM IPAD'),
(N'Film for Mobile and Tablet' ,N'FILM IPHONE' ,N'Film for Mobile and Tablet' ,N'FILM IPHONE'),
(N'Film for Mobile and Tablet' ,N'FILM IPOD' ,N'Film for Mobile and Tablet' ,N'FILM IPOD'),
(N'Film for Mobile and Tablet' ,N'FILM IPOD CLASSIC' ,N'Film for Mobile and Tablet' ,N'FILM IPOD CLASSIC'),
(N'Film for Mobile and Tablet' ,N'FILM IPOD NANO' ,N'Film for Mobile and Tablet' ,N'FILM IPOD NANO'),
(N'Film for Mobile and Tablet' ,N'FILM IPOD TOUCH' ,N'Film for Mobile and Tablet' ,N'FILM IPOD TOUCH'),
(N'Film for Mobile and Tablet' ,N'FILM MACBOOK' ,N'Film for Mobile and Tablet' ,N'FILM MACBOOK'),
(N'Film for Mobile and Tablet' ,N'FILM NOTEBOOK' ,N'Film for Mobile and Tablet' ,N'FILM NOTEBOOK'),
(N'Film for Mobile and Tablet' ,N'FILM OTHER' ,N'Film for Mobile and Tablet' ,N'FILM OTHER'),
(N'Film for Mobile and Tablet' ,N'FILM SMARTPHONE' ,N'Film for Mobile and Tablet' ,N'FILM SMARTPHONE'),
(N'Film for Mobile and Tablet' ,N'FILM TABLET' ,N'Film for Mobile and Tablet' ,N'FILM TABLET'),
(N'Film for Mobile and Tablet' ,N'MAEWANG FILM FOR MOBILE AND TABLET' ,N'Film for Mobile and Tablet' ,N'MAEWANG FILM FOR MOBILE AND TABLET'),
(N'Film for Mobile and Tablet' ,N'OTHER PROTECTION' ,N'Film for Mobile and Tablet' ,N'OTHER PROTECTION'),
(N'Film for Mobile and Tablet' ,N'SMARTPHONE' ,N'Film for Mobile and Tablet' ,N'SMARTPHONE'),
(N'Flash Drive and Memory Card' ,N'NULL' ,N'Flash Drive and Memory Card' ,N'NULL'),
(N'Flash Drive and Memory Card' ,N'BACKUP STATION' ,N'Flash Drive and Memory Card' ,N'BACKUP STATION'),
(N'Flash Drive and Memory Card' ,N'BLANK CD, DVD' ,N'Flash Drive and Memory Card' ,N'BLANK CD, DVD'),
(N'Flash Drive and Memory Card' ,N'CARD' ,N'Flash Drive and Memory Card' ,N'CARD'),
(N'Flash Drive and Memory Card' ,N'CARD ADAPTER' ,N'Flash Drive and Memory Card' ,N'CARD ADAPTER'),
(N'Flash Drive and Memory Card' ,N'COMPACT FLASH' ,N'Flash Drive and Memory Card' ,N'COMPACT FLASH'),
(N'Flash Drive and Memory Card' ,N'DISC' ,N'Flash Drive and Memory Card' ,N'DISC'),
(N'Flash Drive and Memory Card' ,N'DUAL DRIVE' ,N'Flash Drive and Memory Card' ,N'DUAL DRIVE'),
(N'Flash Drive and Memory Card' ,N'ETC' ,N'Flash Drive and Memory Card' ,N'ETC'),
(N'Flash Drive and Memory Card' ,N'FLASH CARD' ,N'Flash Drive and Memory Card' ,N'FLASH CARD'),
(N'Flash Drive and Memory Card' ,N'FLOPPY DISK' ,N'Flash Drive and Memory Card' ,N'FLOPPY DISK'),
(N'Flash Drive and Memory Card' ,N'ITRUST' ,N'Flash Drive and Memory Card' ,N'ITRUST'),
(N'Flash Drive and Memory Card' ,N'LIGHTNING FLASH DRIVE' ,N'Flash Drive and Memory Card' ,N'LIGHTNING FLASH DRIVE'),
(N'Flash Drive and Memory Card' ,N'MEMORY CARD' ,N'Flash Drive and Memory Card' ,N'MEMORY CARD'),
(N'Flash Drive and Memory Card' ,N'MICRO SD' ,N'Flash Drive and Memory Card' ,N'MICRO SD'),
(N'Flash Drive and Memory Card' ,N'MICRO SD CARD' ,N'Flash Drive and Memory Card' ,N'MICRO SD CARD'),
(N'Flash Drive and Memory Card' ,N'PORTABLE SSD' ,N'Flash Drive and Memory Card' ,N'PORTABLE SSD'),
(N'Flash Drive and Memory Card' ,N'READER AND HUB' ,N'Flash Drive and Memory Card' ,N'READER AND HUB'),
(N'Flash Drive and Memory Card' ,N'SD CARD' ,N'Flash Drive and Memory Card' ,N'SD CARD'),
(N'Flash Drive and Memory Card' ,N'TAPE' ,N'Flash Drive and Memory Card' ,N'TAPE'),
(N'Flash Drive and Memory Card' ,N'USB DRIVE' ,N'Flash Drive and Memory Card' ,N'USB DRIVE'),
(N'Flash Drive and Memory Card' ,N'USB ON THE GO (OTG)' ,N'Flash Drive and Memory Card' ,N'USB ON THE GO (OTG)'),
(N'Flash Drive and Memory Card' ,N'X-DRIVE' ,N'Flash Drive and Memory Card' ,N'X-DRIVE'),
(N'Flash Drive and Memory Card' ,N'XX' ,N'Flash Drive and Memory Card' ,N'XX'),
(N'Gadget' ,N'CAMERA' ,N'Gadget' ,N'CAMERA'),
(N'Gadget' ,N'CAR GADGET' ,N'Gadget' ,N'CAR GADGET'),
(N'Gadget' ,N'GADGET ACCESSORIES' ,N'Gadget' ,N'GADGET ACCESSORIES'),
(N'Gadget' ,N'INNOVATION GADGET' ,N'Gadget' ,N'INNOVATION GADGET'),
(N'Gadget' ,N'LIFESTYLE' ,N'Gadget' ,N'LIFESTYLE'),
(N'Gadget' ,N'LIFESTYLE GADGET' ,N'Gadget' ,N'LIFESTYLE GADGET'),
(N'Gadget' ,N'MOBILE PHONE GADGET' ,N'Gadget' ,N'MOBILE PHONE GADGET'),
(N'Gadget' ,N'PERSONAL GADGET' ,N'Gadget' ,N'PERSONAL GADGET'),
(N'Gadget' ,N'REDEEM' ,N'Gadget' ,N'REDEEM'),
(N'Gadget' ,N'TRAVEL' ,N'Gadget' ,N'TRAVEL'),
(N'Gadget' ,N'TRAVEL GADGET' ,N'Gadget' ,N'TRAVEL GADGET'),
(N'Gadget' ,N'VISUALIZATION' ,N'Gadget' ,N'VISUALIZATION'),
(N'Gaming Desktop' ,N'HP GAMING DESKTOP' ,N'Gaming Desktop' ,N'HP GAMING DESKTOP'),
(N'Gaming Desktop' ,N'MSI GAMING DESKTOP' ,N'Gaming Desktop' ,N'MSI GAMING DESKTOP'),
(N'Gaming Gear' ,N'.' ,N'Gaming Gear' ,N'.'),
(N'Gaming Gear' ,N'CONSOLE' ,N'Gaming Gear' ,N'CONSOLE'),
(N'Gaming Gear' ,N'CONSOLE & HANDHELD' ,N'Gaming Gear' ,N'CONSOLE & HANDHELD'),
(N'Gaming Gear' ,N'CONSOLE ACCESSORIES' ,N'Gaming Gear' ,N'CONSOLE ACCESSORIES'),
(N'Gaming Gear' ,N'E-SPORT ACCESSORIES' ,N'Gaming Gear' ,N'E-SPORT ACCESSORIES'),
(N'Gaming Gear' ,N'GAME' ,N'Gaming Gear' ,N'GAME'),
(N'Gaming Gear' ,N'GAMES' ,N'Gaming Gear' ,N'GAMES'),
(N'Gaming Gear' ,N'GAMING CHAIRS' ,N'Gaming Gear' ,N'GAMING CHAIRS'),
(N'Gaming Gear' ,N'GAMING COMBO SET' ,N'Gaming Gear' ,N'GAMING COMBO SET'),
(N'Gaming Gear' ,N'GAMING CONTROLLER' ,N'Gaming Gear' ,N'GAMING CONTROLLER'),
(N'Gaming Gear' ,N'GAMING FURNITURE' ,N'Gaming Gear' ,N'GAMING FURNITURE'),
(N'Gaming Gear' ,N'GAMING GEAR ACCESSORIES' ,N'Gaming Gear' ,N'GAMING GEAR ACCESSORIES'),
(N'Gaming Gear' ,N'GAMING HEADPHONE' ,N'Gaming Gear' ,N'GAMING HEADPHONE'),
(N'Gaming Gear' ,N'GAMING HEADSET' ,N'Gaming Gear' ,N'GAMING HEADSET'),
(N'Gaming Gear' ,N'GAMING MOUSE & KEYBOARD & MOUSE PAD' ,N'Gaming Gear' ,N'GAMING MOUSE & KEYBOARD & MOUSE PAD'),
(N'Gaming Gear' ,N'GAMING TABLE' ,N'Gaming Gear' ,N'GAMING TABLE'),
(N'Gaming Gear' ,N'GAMING VR' ,N'Gaming Gear' ,N'GAMING VR'),
(N'Gaming Gear' ,N'MOBILE GAMING' ,N'Gaming Gear' ,N'MOBILE GAMING'),
(N'Gaming Gear' ,N'SIMULATOR' ,N'Gaming Gear' ,N'SIMULATOR'),
(N'Gaming Notebook' ,N'ASUS GAMING NOTEBOOK' ,N'Notebook' ,N'Standard Notebook'),
(N'Gift Card' ,N'DIGITAL' ,N'Gift Card' ,N'DIGITAL'),
(N'Gift Card' ,N'PHYSICAL' ,N'Gift Card' ,N'PHYSICAL'),
(N'Gift Ideas' ,N'NULL' ,N'Gift Ideas' ,N'NULL'),
(N'Gift Ideas' ,N'.' ,N'Gift Ideas' ,N'.'),
(N'Gift Ideas' ,N'ACTION CAM' ,N'Gift Ideas' ,N'ACTION CAM'),
(N'Gift Ideas' ,N'ALARM CLOCK' ,N'Gift Ideas' ,N'ALARM CLOCK'),
(N'Gift Ideas' ,N'BAG' ,N'Gift Ideas' ,N'BAG'),
(N'Gift Ideas' ,N'BED' ,N'Gift Ideas' ,N'BED'),
(N'Gift Ideas' ,N'BICYCLE' ,N'Gift Ideas' ,N'BICYCLE'),
(N'Gift Ideas' ,N'BULB' ,N'Gift Ideas' ,N'BULB'),
(N'Gift Ideas' ,N'CLEANER' ,N'Gift Ideas' ,N'CLEANER'),
(N'Gift Ideas' ,N'COUPON' ,N'Gift Ideas' ,N'COUPON'),
(N'Gift Ideas' ,N'DUST COVER' ,N'Gift Ideas' ,N'DUST COVER'),
(N'Gift Ideas' ,N'FOOT REST' ,N'Gift Ideas' ,N'FOOT REST'),
(N'Gift Ideas' ,N'HDD' ,N'Gift Ideas' ,N'HDD'),
(N'Gift Ideas' ,N'HEADPHONE' ,N'Gift Ideas' ,N'HEADPHONE'),
(N'Gift Ideas' ,N'JUICER' ,N'Gift Ideas' ,N'JUICER'),
(N'Gift Ideas' ,N'KETTLE' ,N'Gift Ideas' ,N'KETTLE'),
(N'Gift Ideas' ,N'LUGGAGE' ,N'Gift Ideas' ,N'LUGGAGE'),
(N'Gift Ideas' ,N'MINI DV TAPE' ,N'Gift Ideas' ,N'MINI DV TAPE'),
(N'Gift Ideas' ,N'MKTG-MDF' ,N'Gift Ideas' ,N'MKTG-MDF'),
(N'Gift Ideas' ,N'MP3' ,N'Gift Ideas' ,N'MP3'),
(N'Gift Ideas' ,N'MS' ,N'Gift Ideas' ,N'MS'),
(N'Gift Ideas' ,N'NAME CARD' ,N'Gift Ideas' ,N'NAME CARD'),
(N'Gift Ideas' ,N'NECKSTRAP' ,N'Gift Ideas' ,N'NECKSTRAP'),
(N'Gift Ideas' ,N'NET SIM' ,N'Gift Ideas' ,N'NET SIM'),
(N'Gift Ideas' ,N'ORGANIZER' ,N'Gift Ideas' ,N'ORGANIZER'),
(N'Gift Ideas' ,N'PILLOW' ,N'Gift Ideas' ,N'PILLOW'),
(N'Gift Ideas' ,N'PLUG ADAPTER' ,N'Gift Ideas' ,N'PLUG ADAPTER'),
(N'Gift Ideas' ,N'PRE-BAG/BACKPACK' ,N'Gift Ideas' ,N'PRE-BAG/BACKPACK'),
(N'Gift Ideas' ,N'PRE-CLEANER' ,N'Gift Ideas' ,N'PRE-CLEANER'),
(N'Gift Ideas' ,N'PRE-DISC' ,N'Gift Ideas' ,N'PRE-DISC'),
(N'Gift Ideas' ,N'PRE-FAN' ,N'Gift Ideas' ,N'PRE-FAN'),
(N'Gift Ideas' ,N'PRE-GIFT SET' ,N'Gift Ideas' ,N'PRE-GIFT SET'),
(N'Gift Ideas' ,N'PRE-HDD' ,N'Gift Ideas' ,N'PRE-HDD'),
(N'Gift Ideas' ,N'PRE-HEADPHONE' ,N'Gift Ideas' ,N'PRE-HEADPHONE'),
(N'Gift Ideas' ,N'PRE-INK EPSON 73N' ,N'Gift Ideas' ,N'PRE-INK EPSON 73N'),
(N'Gift Ideas' ,N'PRE-MEMORY CARD' ,N'Gift Ideas' ,N'PRE-MEMORY CARD'),
(N'Gift Ideas' ,N'PREMIUM' ,N'Gift Ideas' ,N'PREMIUM'),
(N'Gift Ideas' ,N'PREMIUM PA-LRIS BUNDLE PACK' ,N'Gift Ideas' ,N'PREMIUM PA-LRIS BUNDLE PACK'),
(N'Gift Ideas' ,N'PRE-MOUSE' ,N'Gift Ideas' ,N'PRE-MOUSE'),
(N'Gift Ideas' ,N'PRE-ODD' ,N'Gift Ideas' ,N'PRE-ODD'),
(N'Gift Ideas' ,N'PRE-OTHER' ,N'Gift Ideas' ,N'PRE-OTHER'),
(N'Gift Ideas' ,N'PRE-PRINTER' ,N'Gift Ideas' ,N'PRE-PRINTER'),
(N'Gift Ideas' ,N'PRE-PROTECTION K/B' ,N'Gift Ideas' ,N'PRE-PROTECTION K/B'),
(N'Gift Ideas' ,N'PRE-PROTECTION LCD' ,N'Gift Ideas' ,N'PRE-PROTECTION LCD'),
(N'Gift Ideas' ,N'PRE-RAM NB 1 GB' ,N'Gift Ideas' ,N'PRE-RAM NB 1 GB'),
(N'Gift Ideas' ,N'PRE-RAM NB 2 GB' ,N'Gift Ideas' ,N'PRE-RAM NB 2 GB'),
(N'Gift Ideas' ,N'PRE-SMALL SOFT CASE' ,N'Gift Ideas' ,N'PRE-SMALL SOFT CASE'),
(N'Gift Ideas' ,N'PRE-SOFTCASE' ,N'Gift Ideas' ,N'PRE-SOFTCASE'),
(N'Gift Ideas' ,N'PRE-SPEAKER' ,N'Gift Ideas' ,N'PRE-SPEAKER'),
(N'Gift Ideas' ,N'PRE-TRIPOD' ,N'Gift Ideas' ,N'PRE-TRIPOD'),
(N'Gift Ideas' ,N'PRE-T-SHIRT-CREAM' ,N'Gift Ideas' ,N'PRE-T-SHIRT-CREAM'),
(N'Gift Ideas' ,N'PRE-USB/MP3/MP4' ,N'Gift Ideas' ,N'PRE-USB/MP3/MP4'),
(N'Gift Ideas' ,N'PRE-WEBCAM' ,N'Gift Ideas' ,N'PRE-WEBCAM'),
(N'Gift Ideas' ,N'PRINTER แถม HP - COMPAQ' ,N'Gift Ideas' ,N'PRINTER แถม HP - COMPAQ'),
(N'Gift Ideas' ,N'RAM NB 256 MB ของแถม' ,N'Gift Ideas' ,N'RAM NB 256 MB ของแถม'),
(N'Gift Ideas' ,N'RAM NB 512 MB ของแถม' ,N'Gift Ideas' ,N'RAM NB 512 MB ของแถม'),
(N'Gift Ideas' ,N'RAM PC BRAND  512MB  ของแถม' ,N'Gift Ideas' ,N'RAM PC BRAND  512MB  ของแถม'),
(N'Gift Ideas' ,N'RAM แถม IMAC' ,N'Gift Ideas' ,N'RAM แถม IMAC'),
(N'Gift Ideas' ,N'REDEEM' ,N'Gift Ideas' ,N'REDEEM'),
(N'Gift Ideas' ,N'SCALE' ,N'Gift Ideas' ,N'SCALE'),
(N'Gift Ideas' ,N'SKIN' ,N'Gift Ideas' ,N'SKIN'),
(N'Gift Ideas' ,N'SOFT CASE' ,N'Gift Ideas' ,N'SOFT CASE'),
(N'Gift Ideas' ,N'SPEAKER' ,N'Gift Ideas' ,N'SPEAKER'),
(N'Gift Ideas' ,N'SPOTLIGHT' ,N'Gift Ideas' ,N'SPOTLIGHT'),
(N'Gift Ideas' ,N'USB DRIVE' ,N'Gift Ideas' ,N'USB DRIVE'),
(N'Gift Ideas' ,N'XX' ,N'Gift Ideas' ,N'XX'),
(N'Gift Ideas' ,N'กระเป๋า กล้อง CANON' ,N'Gift Ideas' ,N'กระเป๋า กล้อง CANON'),
(N'Gift Ideas' ,N'แถมสำหรับ NB ACER' ,N'Gift Ideas' ,N'แถมสำหรับ NB ACER'),
(N'Gift Ideas' ,N'แถมสำหรับ NB ASUS' ,N'Gift Ideas' ,N'แถมสำหรับ NB ASUS'),
(N'Gift Ideas' ,N'แถมสำหรับ NB BENQ' ,N'Gift Ideas' ,N'แถมสำหรับ NB BENQ'),
(N'Gift Ideas' ,N'แถมสำหรับ NB COMPAQ' ,N'Gift Ideas' ,N'แถมสำหรับ NB COMPAQ'),
(N'Gift Ideas' ,N'แถมสำหรับ NB LENOVO' ,N'Gift Ideas' ,N'แถมสำหรับ NB LENOVO'),
(N'Gift Ideas' ,N'แถมสำหรับ NB TOSHIBA' ,N'Gift Ideas' ,N'แถมสำหรับ NB TOSHIBA'),
(N'Gift Ideas' ,N'แผ่น DVD' ,N'Gift Ideas' ,N'แผ่น DVD'),
(N'Graphic Card' ,N'NULL' ,N'Graphic Card' ,N'NULL'),
(N'Graphic Card' ,N'-' ,N'Graphic Card' ,N'-'),
(N'Graphic Card' ,N'.' ,N'Graphic Card' ,N'.'),
(N'Graphic Card' ,N'AMD 5000 SERIES' ,N'Graphic Card' ,N'AMD 5000 SERIES'),
(N'Graphic Card' ,N'AMD 6000 SERIES' ,N'Graphic Card' ,N'AMD 6000 SERIES'),
(N'Graphic Card' ,N'AMD 7000 SERIES' ,N'Graphic Card' ,N'AMD 7000 SERIES'),
(N'Graphic Card' ,N'AMD R7 SERIES' ,N'Graphic Card' ,N'AMD R7 SERIES'),
(N'Graphic Card' ,N'AMD R9 SERIES' ,N'Graphic Card' ,N'AMD R9 SERIES'),
(N'Graphic Card' ,N'AMD RADEON PRO 6000 SERIES' ,N'Graphic Card' ,N'AMD RADEON PRO 6000 SERIES'),
(N'Graphic Card' ,N'AMD RADEON PRO W5000 SERIES' ,N'Graphic Card' ,N'AMD RADEON PRO W5000 SERIES'),
(N'Graphic Card' ,N'AMD RADEON PRO W6000 SERIES' ,N'Graphic Card' ,N'AMD RADEON PRO W6000 SERIES'),
(N'Graphic Card' ,N'AMD RADEON PRO WX2000 SERIES' ,N'Graphic Card' ,N'AMD RADEON PRO WX2000 SERIES'),
(N'Graphic Card' ,N'AMD RADEON PRO WX3000 SERIES' ,N'Graphic Card' ,N'AMD RADEON PRO WX3000 SERIES'),
(N'Graphic Card' ,N'AMD RADEON RX 5000 SERIES' ,N'Graphic Card' ,N'AMD RADEON RX 5000 SERIES'),
(N'Graphic Card' ,N'AMD RADEON RX 6000 SERIES' ,N'Graphic Card' ,N'AMD RADEON RX 6000 SERIES'),
(N'Graphic Card' ,N'AMD RADEON RX 7000 SERIES' ,N'Graphic Card' ,N'AMD RADEON RX 7000 SERIES'),
(N'Graphic Card' ,N'AMD RADEON RX 9000 SERIES' ,N'Graphic Card' ,N'AMD RADEON RX 9000 SERIES'),
(N'Graphic Card' ,N'AMD RADEON VII SERIES' ,N'Graphic Card' ,N'AMD RADEON VII SERIES'),
(N'Graphic Card' ,N'AMD RX SERIES' ,N'Graphic Card' ,N'AMD RX SERIES'),
(N'Graphic Card' ,N'ATI' ,N'Graphic Card' ,N'ATI'),
(N'Graphic Card' ,N'CAPTURE CARD' ,N'Graphic Card' ,N'CAPTURE CARD'),
(N'Graphic Card' ,N'CLS' ,N'Graphic Card' ,N'CLS'),
(N'Graphic Card' ,N'DEMO' ,N'Graphic Card' ,N'DEMO'),
(N'Graphic Card' ,N'ETC' ,N'Graphic Card' ,N'ETC'),
(N'Graphic Card' ,N'GIGABYTE' ,N'Graphic Card' ,N'GIGABYTE'),
(N'Graphic Card' ,N'INTEL ARC A-SERIES' ,N'Graphic Card' ,N'INTEL ARC A-SERIES'),
(N'Graphic Card' ,N'LEGACY' ,N'Graphic Card' ,N'LEGACY'),
(N'Graphic Card' ,N'NVIDIA' ,N'Graphic Card' ,N'NVIDIA'),
(N'Graphic Card' ,N'NVIDIA 1000 SERIES' ,N'Graphic Card' ,N'NVIDIA 1000 SERIES'),
(N'Graphic Card' ,N'NVIDIA 1600 SERIES' ,N'Graphic Card' ,N'NVIDIA 1600 SERIES'),
(N'Graphic Card' ,N'NVIDIA 1650 SERIES' ,N'Graphic Card' ,N'NVIDIA 1650 SERIES'),
(N'Graphic Card' ,N'NVIDIA 200 SERIES' ,N'Graphic Card' ,N'NVIDIA 200 SERIES'),
(N'Graphic Card' ,N'NVIDIA 2000 SERIES' ,N'Graphic Card' ,N'NVIDIA 2000 SERIES'),
(N'Graphic Card' ,N'NVIDIA 3000 SERIES' ,N'Graphic Card' ,N'NVIDIA 3000 SERIES'),
(N'Graphic Card' ,N'NVIDIA 400 SERIES' ,N'Graphic Card' ,N'NVIDIA 400 SERIES'),
(N'Graphic Card' ,N'NVIDIA 4000 SERIES' ,N'Graphic Card' ,N'NVIDIA 4000 SERIES'),
(N'Graphic Card' ,N'NVIDIA 5000 SERIES' ,N'Graphic Card' ,N'NVIDIA 5000 SERIES'),
(N'Graphic Card' ,N'NVIDIA 600 SERIES' ,N'Graphic Card' ,N'NVIDIA 600 SERIES'),
(N'Graphic Card' ,N'NVIDIA 700 SERIES' ,N'Graphic Card' ,N'NVIDIA 700 SERIES'),
(N'Graphic Card' ,N'NVIDIA 900 SERIES' ,N'Graphic Card' ,N'NVIDIA 900 SERIES'),
(N'Graphic Card' ,N'NVIDIA QUADRO' ,N'Graphic Card' ,N'NVIDIA QUADRO'),
(N'Graphic Card' ,N'QUADDRO' ,N'Graphic Card' ,N'QUADDRO'),
(N'Graphic Card' ,N'RADEON RX VEGA 64' ,N'Graphic Card' ,N'RADEON RX VEGA 64'),
(N'Graphic Card' ,N'SOUNDCARD' ,N'Graphic Card' ,N'SOUNDCARD'),
(N'Graphic Card' ,N'TUNER' ,N'Graphic Card' ,N'TUNER'),
(N'Graphic Card' ,N'TV TUNER' ,N'Graphic Card' ,N'TV TUNER'),
(N'Headphone' ,N'NULL' ,N'Headphone' ,N'NULL'),
(N'Headphone' ,N'.' ,N'Headphone' ,N'.'),
(N'Headphone' ,N'BLUETOOTH HEADSET' ,N'Headphone' ,N'BLUETOOTH HEADSET'),
(N'Headphone' ,N'DEMO UNIT' ,N'Headphone' ,N'DEMO UNIT'),
(N'Headphone' ,N'EARBUD' ,N'Headphone' ,N'EARBUD'),
(N'Headphone' ,N'EARBUD WIRELESS' ,N'Headphone' ,N'EARBUD WIRELESS'),
(N'Headphone' ,N'EARBUD WITH MIC' ,N'Headphone' ,N'EARBUD WITH MIC'),
(N'Headphone' ,N'EARHOOK' ,N'Headphone' ,N'EARHOOK'),
(N'Headphone' ,N'GAMING HEADSET' ,N'Headphone' ,N'GAMING HEADSET'),
(N'Headphone' ,N'HEADPHONE' ,N'Headphone' ,N'HEADPHONE'),
(N'Headphone' ,N'HEADPHONE ACCESSROY' ,N'Headphone' ,N'HEADPHONE ACCESSROY'),
(N'Headphone' ,N'HEADPHONE GRADE B' ,N'Headphone' ,N'HEADPHONE GRADE B'),
(N'Headphone' ,N'HEADPHONE ON EAR' ,N'Headphone' ,N'HEADPHONE ON EAR'),
(N'Headphone' ,N'HEADPHONE WIRELESS' ,N'Headphone' ,N'HEADPHONE WIRELESS'),
(N'Headphone' ,N'HEADPHONE WITH MIC' ,N'Headphone' ,N'HEADPHONE WITH MIC'),
(N'Headphone' ,N'HEADSET BLUTOOTH' ,N'Headphone' ,N'HEADSET BLUTOOTH'),
(N'Headphone' ,N'IN EAR' ,N'Headphone' ,N'IN EAR'),
(N'Headphone' ,N'IN EAR WIRELESS' ,N'Headphone' ,N'IN EAR WIRELESS'),
(N'Headphone' ,N'INEAR' ,N'Headphone' ,N'INEAR'),
(N'Headphone' ,N'INEAR WITH MIC' ,N'Headphone' ,N'INEAR WITH MIC'),
(N'Headphone' ,N'INEAR WITH MIC WIRELESS' ,N'Headphone' ,N'INEAR WITH MIC WIRELESS'),
(N'Headphone' ,N'MAEWANG HEADPHONE' ,N'Headphone' ,N'MAEWANG HEADPHONE'),
(N'Headphone' ,N'OPEN EAR' ,N'Headphone' ,N'OPEN EAR'),
(N'Headphone' ,N'PROMOTION CODE' ,N'Headphone' ,N'PROMOTION CODE'),
(N'Headphone' ,N'SOUNDCARD' ,N'Headphone' ,N'SOUNDCARD'),
(N'Headphone' ,N'TRUE WIRELESS' ,N'Headphone' ,N'TRUE WIRELESS'),
(N'Health & Sport' ,N'GENERAL HEALTH PRODUCT' ,N'Health & Sport' ,N'GENERAL HEALTH PRODUCT'),
(N'Health & Sport' ,N'GYM & FITNESS EQUIPMENT' ,N'Health & Sport' ,N'GYM & FITNESS EQUIPMENT'),
(N'Health & Sport' ,N'HEALTH & SPORT ACCESSORIES' ,N'Health & Sport' ,N'HEALTH & SPORT ACCESSORIES'),
(N'Health & Sport' ,N'SMART HEALTH TECHNOLOGY' ,N'Health & Sport' ,N'SMART HEALTH TECHNOLOGY'),
(N'Hobby' ,N'FIGURE' ,N'Hobby' ,N'FIGURE'),
(N'Hobby' ,N'MINER' ,N'Hobby' ,N'MINER'),
(N'Home Appliance' ,N'AIR CON ACCESSORIES' ,N'Home Appliance' ,N'AIR CON ACCESSORIES'),
(N'Home Appliance' ,N'AIR CON CEILING TYPE' ,N'Home Appliance' ,N'AIR CON CEILING TYPE'),
(N'Home Appliance' ,N'AIR CON MOVEABLE' ,N'Home Appliance' ,N'AIR CON MOVEABLE'),
(N'Home Appliance' ,N'AIR CON WALL TYPE' ,N'Home Appliance' ,N'AIR CON WALL TYPE'),
(N'Home Appliance' ,N'AIR CON WALL TYPE INVERTER' ,N'Home Appliance' ,N'AIR CON WALL TYPE INVERTER'),
(N'Home Appliance' ,N'AIR CON WALL TYPE INVERTER DEMO' ,N'Home Appliance' ,N'AIR CON WALL TYPE INVERTER DEMO'),
(N'Home Appliance' ,N'DISHWASHER' ,N'Home Appliance' ,N'DISHWASHER'),
(N'Home Appliance' ,N'ELECTRIC SHOWER' ,N'Home Appliance' ,N'ELECTRIC SHOWER'),
(N'Home Appliance' ,N'HA ACCESSORIES' ,N'Home Appliance' ,N'HA ACCESSORIES'),
(N'Home Appliance' ,N'REFRIGERATOR 1 DR' ,N'Home Appliance' ,N'REFRIGERATOR 1 DR'),
(N'Home Appliance' ,N'REFRIGERATOR 2 DR' ,N'Home Appliance' ,N'REFRIGERATOR 2 DR'),
(N'Home Appliance' ,N'REFRIGERATOR 3 DR' ,N'Home Appliance' ,N'REFRIGERATOR 3 DR'),
(N'Home Appliance' ,N'REFRIGERATOR 4 DR' ,N'Home Appliance' ,N'REFRIGERATOR 4 DR'),
(N'Home Appliance' ,N'REFRIGERATOR MULTI DR' ,N'Home Appliance' ,N'REFRIGERATOR MULTI DR'),
(N'Home Appliance' ,N'REFRIGERATOR SIDE BY SIDE' ,N'Home Appliance' ,N'REFRIGERATOR SIDE BY SIDE'),
(N'Home Appliance' ,N'SERVICE HA' ,N'Home Appliance' ,N'SERVICE HA'),
(N'Home Appliance' ,N'WASHING MACHINE 2 TUBS' ,N'Home Appliance' ,N'WASHING MACHINE 2 TUBS'),
(N'Home Appliance' ,N'WASHING MACHINE ACCESSORY' ,N'Home Appliance' ,N'WASHING MACHINE ACCESSORY'),
(N'Home Appliance' ,N'WASHING MACHINE DRYER' ,N'Home Appliance' ,N'WASHING MACHINE DRYER'),
(N'Home Appliance' ,N'WASHING MACHINE FRONT LOAD' ,N'Home Appliance' ,N'WASHING MACHINE FRONT LOAD'),
(N'Home Appliance' ,N'WASHING MACHINE PREMIUM' ,N'Home Appliance' ,N'WASHING MACHINE PREMIUM'),
(N'Home Appliance' ,N'WASHING MACHINE STYLER' ,N'Home Appliance' ,N'WASHING MACHINE STYLER'),
(N'Home Appliance' ,N'WASHING MACHINE TOP LOAD' ,N'Home Appliance' ,N'WASHING MACHINE TOP LOAD'),
(N'Home Appliance' ,N'WASHING MACHINE WASHER & DRYER' ,N'Home Appliance' ,N'WASHING MACHINE WASHER & DRYER'),
(N'Home Appliance' ,N'WATER DISPENSER' ,N'Home Appliance' ,N'WATER DISPENSER'),
(N'Home Appliance' ,N'WATER HEATER' ,N'Home Appliance' ,N'WATER HEATER'),
(N'Home Appliance' ,N'WATER HEATER PREMIUM' ,N'Home Appliance' ,N'WATER HEATER PREMIUM'),
(N'Home Appliance' ,N'WATER PURIFIER' ,N'Home Appliance' ,N'WATER PURIFIER'),
(N'Home Appliance' ,N'WINE CELLAR' ,N'Home Appliance' ,N'WINE CELLAR'),
(N'Home Appliance Demo' ,N'REFRIGERATOR 2 DR DEMO' ,N'Home Appliance Demo' ,N'REFRIGERATOR 2 DR DEMO'),
(N'Home Appliance Demo' ,N'TV DEMO' ,N'Home Appliance Demo' ,N'TV DEMO'),
(N'Home Appliance Demo' ,N'WALL AIR CON' ,N'Home Appliance Demo' ,N'WALL AIR CON'),
(N'Home Appliance Demo' ,N'WASHING MACHINE DRYER DEMO' ,N'Home Appliance Demo' ,N'WASHING MACHINE DRYER DEMO'),
(N'Home Entertainment' ,N'NULL' ,N'Home Entertainment' ,N'NULL'),
(N'Home Entertainment' ,N'.' ,N'Home Entertainment' ,N'.'),
(N'Home Entertainment' ,N'CCTV' ,N'Home Entertainment' ,N'CCTV'),
(N'Home Entertainment' ,N'DVD PLAYER' ,N'Home Entertainment' ,N'DVD PLAYER'),
(N'Home Entertainment' ,N'HIFI SYSTEM' ,N'Home Entertainment' ,N'HIFI SYSTEM'),
(N'Huawei Aiot' ,N'HUAWEI HOME AUTOMATION' ,N'Huawei Aiot' ,N'HUAWEI HOME AUTOMATION'),
(N'Ink and Toner' ,N'3D PRINTER FILAMENT' ,N'Ink and Toner' ,N'3D PRINTER FILAMENT'),
(N'Ink and Toner' ,N'INK BOTTLE' ,N'Ink and Toner' ,N'INK BOTTLE'),
(N'Ink and Toner' ,N'INK CARTRIDGE' ,N'Ink and Toner' ,N'INK CARTRIDGE'),
(N'Ink and Toner' ,N'RIBBON CATRIDGE' ,N'Ink and Toner' ,N'RIBBON CATRIDGE'),
(N'Ink and Toner' ,N'SPECIAL INK' ,N'Ink and Toner' ,N'SPECIAL INK'),
(N'Ink and Toner' ,N'TONER ORIGINAL' ,N'Ink and Toner' ,N'TONER ORIGINAL'),
(N'Internal Harddrive' ,N'NULL' ,N'Internal Harddrive' ,N'NULL'),
(N'Internal Harddrive' ,N'DEMO' ,N'Internal Harddrive' ,N'DEMO'),
(N'Internal Harddrive' ,N'ETC' ,N'Internal Harddrive' ,N'ETC'),
(N'Internal Harddrive' ,N'HARDDRIVE FOR CCTV' ,N'Internal Harddrive' ,N'HARDDRIVE FOR CCTV'),
(N'Internal Harddrive' ,N'HARDDRIVE FOR ENTERPRISE' ,N'Internal Harddrive' ,N'HARDDRIVE FOR ENTERPRISE'),
(N'Internal Harddrive' ,N'HARDDRIVE FOR NAS' ,N'Internal Harddrive' ,N'HARDDRIVE FOR NAS'),
(N'Internal Harddrive' ,N'HARDDRIVE FOR NOTEBOOK' ,N'Internal Harddrive' ,N'HARDDRIVE FOR NOTEBOOK'),
(N'Internal Harddrive' ,N'HARDDRIVE FOR PC' ,N'Internal Harddrive' ,N'HARDDRIVE FOR PC'),
(N'Internal Harddrive' ,N'HDD ENCLOSURE' ,N'Internal Harddrive' ,N'HDD ENCLOSURE'),
(N'Internal Harddrive' ,N'HDD EXTERNAL' ,N'Internal Harddrive' ,N'HDD EXTERNAL'),
(N'Internal Harddrive' ,N'HDD INTERNAL' ,N'Internal Harddrive' ,N'HDD INTERNAL'),
(N'Internal Harddrive' ,N'HDD NB' ,N'Internal Harddrive' ,N'HDD NB'),
(N'Internal Harddrive' ,N'HDD PLAYER' ,N'Internal Harddrive' ,N'HDD PLAYER'),
(N'Internal Harddrive' ,N'PC 1 TB' ,N'Internal Harddrive' ,N'PC 1 TB'),
(N'Internal Harddrive' ,N'PC 2 TB' ,N'Internal Harddrive' ,N'PC 2 TB'),
(N'Internal Harddrive' ,N'PC 4 TB' ,N'Internal Harddrive' ,N'PC 4 TB'),
(N'Internal Harddrive' ,N'PC 500 GB' ,N'Internal Harddrive' ,N'PC 500 GB'),
(N'Internal Harddrive' ,N'SOLID STATE DRIVE INTERNAL (SSD)' ,N'Internal Harddrive' ,N'SOLID STATE DRIVE INTERNAL (SSD)'),
(N'Internal Harddrive' ,N'XX' ,N'Internal Harddrive' ,N'XX'),
(N'Internal Harddrive' ,N'XXX' ,N'Internal Harddrive' ,N'XXX'),
(N'Internet Of Thing' ,N'SMARTHOME' ,N'Internet Of Thing' ,N'SMARTHOME'),
(N'iPad' ,N'APPLE BUNDLE IPAD 9TH GEN (2021)' ,N'iPad' ,N'APPLE BUNDLE IPAD 9TH GEN (2021)'),
(N'iPad' ,N'APPLE BUNDLE IPAD AIR 4TH GEN (2020)' ,N'iPad' ,N'APPLE BUNDLE IPAD AIR 4TH GEN (2020)'),
(N'iPad' ,N'APPLE BUNDLE IPAD MINI 6 (2021)' ,N'iPad' ,N'APPLE BUNDLE IPAD MINI 6 (2021)'),
(N'iPad' ,N'APPLE BUNDLE IPAD PRO 11-INCH 3RD GEN (2021)' ,N'iPad' ,N'APPLE BUNDLE IPAD PRO 11-INCH 3RD GEN (2021)'),
(N'iPad' ,N'APPLE BUNDLE IPAD PRO 12.9-INCH 5TH GEN (2021)' ,N'iPad' ,N'APPLE BUNDLE IPAD PRO 12.9-INCH 5TH GEN (2021)'),
(N'iPad' ,N'IPAD' ,N'iPad' ,N'IPAD'),
(N'iPad' ,N'IPAD 1' ,N'iPad' ,N'IPAD 1'),
(N'iPad' ,N'IPAD 10TH GEN (2022)' ,N'iPad' ,N'IPAD 10TH GEN (2022)'),
(N'iPad' ,N'IPAD 11TH GEN (2025)' ,N'iPad' ,N'IPAD 11TH GEN (2025)'),
(N'iPad' ,N'IPAD 2' ,N'iPad' ,N'IPAD 2'),
(N'iPad' ,N'IPAD 3' ,N'iPad' ,N'IPAD 3'),
(N'iPad' ,N'IPAD 4' ,N'iPad' ,N'IPAD 4'),
(N'iPad' ,N'IPAD 6TH GEN' ,N'iPad' ,N'IPAD 6TH GEN'),
(N'iPad' ,N'IPAD 7TH GEN (2019)' ,N'iPad' ,N'IPAD 7TH GEN (2019)'),
(N'iPad' ,N'IPAD 8TH GEN (2020)' ,N'iPad' ,N'IPAD 8TH GEN (2020)'),
(N'iPad' ,N'IPAD 9TH GEN (2021)' ,N'iPad' ,N'IPAD 9TH GEN (2021)'),
(N'iPad' ,N'IPAD AIR 1' ,N'iPad' ,N'IPAD AIR 1'),
(N'iPad' ,N'IPAD AIR 10.5 (2019)' ,N'iPad' ,N'IPAD AIR 10.5 (2019)'),
(N'iPad' ,N'IPAD AIR 11 M2 4TH GEN (2024)' ,N'iPad' ,N'IPAD AIR 11 M2 4TH GEN (2024)'),
(N'iPad' ,N'IPAD AIR 11 M3 5TH GEN (2025)' ,N'iPad' ,N'IPAD AIR 11 M3 5TH GEN (2025)'),
(N'iPad' ,N'IPAD AIR 11 M4 6TH GEN (2026)' ,N'iPad' ,N'IPAD AIR 11 M4 6TH GEN (2026)'),
(N'iPad' ,N'IPAD AIR 13 M2 1ST GEN (2024)' ,N'iPad' ,N'IPAD AIR 13 M2 1ST GEN (2024)'),
(N'iPad' ,N'IPAD AIR 13 M3 2ND GEN (2025)' ,N'iPad' ,N'IPAD AIR 13 M3 2ND GEN (2025)'),
(N'iPad' ,N'IPAD AIR 13 M4 3RD GEN (2026)' ,N'iPad' ,N'IPAD AIR 13 M4 3RD GEN (2026)'),
(N'iPad' ,N'IPAD AIR 2' ,N'iPad' ,N'IPAD AIR 2'),
(N'iPad' ,N'IPAD AIR 4TH GEN (2020)' ,N'iPad' ,N'IPAD AIR 4TH GEN (2020)'),
(N'iPad' ,N'IPAD AIR 5TH GEN (2022)' ,N'iPad' ,N'IPAD AIR 5TH GEN (2022)'),
(N'iPad' ,N'IPAD MINI 1' ,N'iPad' ,N'IPAD MINI 1'),
(N'iPad' ,N'IPAD MINI 2' ,N'iPad' ,N'IPAD MINI 2'),
(N'iPad' ,N'IPAD MINI 3' ,N'iPad' ,N'IPAD MINI 3'),
(N'iPad' ,N'IPAD MINI 4' ,N'iPad' ,N'IPAD MINI 4'),
(N'iPad' ,N'IPAD MINI 5 (2019)' ,N'iPad' ,N'IPAD MINI 5 (2019)'),
(N'iPad' ,N'IPAD MINI 6 (2021)' ,N'iPad' ,N'IPAD MINI 6 (2021)'),
(N'iPad' ,N'IPAD MINI 7 (2024)' ,N'iPad' ,N'IPAD MINI 7 (2024)'),
(N'iPad' ,N'IPAD PRO' ,N'iPad' ,N'IPAD PRO'),
(N'iPad' ,N'IPAD PRO 10.5-INCH (2017)' ,N'iPad' ,N'IPAD PRO 10.5-INCH (2017)'),
(N'iPad' ,N'IPAD PRO 11 M4 5TH GEN (2024)' ,N'iPad' ,N'IPAD PRO 11 M4 5TH GEN (2024)'),
(N'iPad' ,N'IPAD PRO 11 M5 6TH GEN (2025)' ,N'iPad' ,N'IPAD PRO 11 M5 6TH GEN (2025)'),
(N'iPad' ,N'IPAD PRO 11-INCH 1ST GEN (2018)' ,N'iPad' ,N'IPAD PRO 11-INCH 1ST GEN (2018)'),
(N'iPad' ,N'IPAD PRO 11-INCH 2ND GEN (2020)' ,N'iPad' ,N'IPAD PRO 11-INCH 2ND GEN (2020)'),
(N'iPad' ,N'IPAD PRO 11-INCH 3RD GEN (2021)' ,N'iPad' ,N'IPAD PRO 11-INCH 3RD GEN (2021)'),
(N'iPad' ,N'IPAD PRO 11-INCH 4TH GEN (2022)' ,N'iPad' ,N'IPAD PRO 11-INCH 4TH GEN (2022)'),
(N'iPad' ,N'IPAD PRO 12.9-INCH 1ST GEN (2015)' ,N'iPad' ,N'IPAD PRO 12.9-INCH 1ST GEN (2015)'),
(N'iPad' ,N'IPAD PRO 12.9-INCH 2ND GEN (2017)' ,N'iPad' ,N'IPAD PRO 12.9-INCH 2ND GEN (2017)'),
(N'iPad' ,N'IPAD PRO 12.9-INCH 3RD GEN (2018)' ,N'iPad' ,N'IPAD PRO 12.9-INCH 3RD GEN (2018)'),
(N'iPad' ,N'IPAD PRO 12.9-INCH 4TH GEN (2020)' ,N'iPad' ,N'IPAD PRO 12.9-INCH 4TH GEN (2020)'),
(N'iPad' ,N'IPAD PRO 12.9-INCH 5TH GEN (2021)' ,N'iPad' ,N'IPAD PRO 12.9-INCH 5TH GEN (2021)'),
(N'iPad' ,N'IPAD PRO 12.9-INCH 6TH GEN (2022)' ,N'iPad' ,N'IPAD PRO 12.9-INCH 6TH GEN (2022)'),
(N'iPad' ,N'IPAD PRO 13 M4 7TH GEN (2024)' ,N'iPad' ,N'IPAD PRO 13 M4 7TH GEN (2024)'),
(N'iPad' ,N'IPAD PRO 13 M5 8TH GEN (2025)' ,N'iPad' ,N'IPAD PRO 13 M5 8TH GEN (2025)'),
(N'iPad' ,N'IPAD PRO 9.7-INCH (2016)' ,N'iPad' ,N'IPAD PRO 9.7-INCH (2016)'),
(N'iPad' ,N'PROMOTION CODE' ,N'iPad' ,N'PROMOTION CODE'),
(N'iPad' ,N'PROMOTION CODE FOR IPAD' ,N'iPad' ,N'PROMOTION CODE FOR IPAD'),
(N'iPad' ,N'RSUIPADUPGRADE62 - 43' ,N'iPad' ,N'RSUIPADUPGRADE62 - 43'),
(N'iPhone' ,N'IPHONE 11' ,N'iPhone' ,N'IPHONE 11'),
(N'iPhone' ,N'IPHONE 11 PRO' ,N'iPhone' ,N'IPHONE 11 PRO'),
(N'iPhone' ,N'IPHONE 11 PRO MAX' ,N'iPhone' ,N'IPHONE 11 PRO MAX'),
(N'iPhone' ,N'IPHONE 12' ,N'iPhone' ,N'IPHONE 12'),
(N'iPhone' ,N'IPHONE 12 MINI' ,N'iPhone' ,N'IPHONE 12 MINI'),
(N'iPhone' ,N'IPHONE 12 PRO' ,N'iPhone' ,N'IPHONE 12 PRO'),
(N'iPhone' ,N'IPHONE 12 PRO MAX' ,N'iPhone' ,N'IPHONE 12 PRO MAX'),
(N'iPhone' ,N'IPHONE 13' ,N'iPhone' ,N'IPHONE 13'),
(N'iPhone' ,N'IPHONE 13 MINI' ,N'iPhone' ,N'IPHONE 13 MINI'),
(N'iPhone' ,N'IPHONE 13 PRO' ,N'iPhone' ,N'IPHONE 13 PRO'),
(N'iPhone' ,N'IPHONE 13 PRO MAX' ,N'iPhone' ,N'IPHONE 13 PRO MAX'),
(N'iPhone' ,N'IPHONE 14' ,N'iPhone' ,N'IPHONE 14'),
(N'iPhone' ,N'IPHONE 14 PLUS' ,N'iPhone' ,N'IPHONE 14 PLUS'),
(N'iPhone' ,N'IPHONE 14 PRO' ,N'iPhone' ,N'IPHONE 14 PRO'),
(N'iPhone' ,N'IPHONE 14 PRO MAX' ,N'iPhone' ,N'IPHONE 14 PRO MAX'),
(N'iPhone' ,N'IPHONE 15' ,N'iPhone' ,N'IPHONE 15'),
(N'iPhone' ,N'IPHONE 15 PLUS' ,N'iPhone' ,N'IPHONE 15 PLUS'),
(N'iPhone' ,N'IPHONE 15 PRO' ,N'iPhone' ,N'IPHONE 15 PRO'),
(N'iPhone' ,N'IPHONE 15 PRO MAX' ,N'iPhone' ,N'IPHONE 15 PRO MAX'),
(N'iPhone' ,N'IPHONE 16' ,N'iPhone' ,N'IPHONE 16'),
(N'iPhone' ,N'IPHONE 16 PLUS' ,N'iPhone' ,N'IPHONE 16 PLUS'),
(N'iPhone' ,N'IPHONE 16 PRO' ,N'iPhone' ,N'IPHONE 16 PRO'),
(N'iPhone' ,N'IPHONE 16 PRO MAX' ,N'iPhone' ,N'IPHONE 16 PRO MAX'),
(N'iPhone' ,N'IPHONE 16E' ,N'iPhone' ,N'IPHONE 16E'),
(N'iPhone' ,N'IPHONE 17' ,N'iPhone' ,N'IPHONE 17'),
(N'iPhone' ,N'IPHONE 17 PRO' ,N'iPhone' ,N'IPHONE 17 PRO'),
(N'iPhone' ,N'IPHONE 17 PRO MAX' ,N'iPhone' ,N'IPHONE 17 PRO MAX'),
(N'iPhone' ,N'IPHONE 17E' ,N'iPhone' ,N'IPHONE 17E'),
(N'iPhone' ,N'IPHONE 3GS' ,N'iPhone' ,N'IPHONE 3GS'),
(N'iPhone' ,N'IPHONE 4' ,N'iPhone' ,N'IPHONE 4'),
(N'iPhone' ,N'IPHONE 4S' ,N'iPhone' ,N'IPHONE 4S'),
(N'iPhone' ,N'IPHONE 5' ,N'iPhone' ,N'IPHONE 5'),
(N'iPhone' ,N'IPHONE 5C' ,N'iPhone' ,N'IPHONE 5C'),
(N'iPhone' ,N'IPHONE 5S' ,N'iPhone' ,N'IPHONE 5S'),
(N'iPhone' ,N'IPHONE 6' ,N'iPhone' ,N'IPHONE 6'),
(N'iPhone' ,N'IPHONE 6 PLUS' ,N'iPhone' ,N'IPHONE 6 PLUS'),
(N'iPhone' ,N'IPHONE 6S' ,N'iPhone' ,N'IPHONE 6S'),
(N'iPhone' ,N'IPHONE 6S PLUS' ,N'iPhone' ,N'IPHONE 6S PLUS'),
(N'iPhone' ,N'IPHONE 7' ,N'iPhone' ,N'IPHONE 7'),
(N'iPhone' ,N'IPHONE 7 PLUS' ,N'iPhone' ,N'IPHONE 7 PLUS'),
(N'iPhone' ,N'IPHONE 8' ,N'iPhone' ,N'IPHONE 8'),
(N'iPhone' ,N'IPHONE 8 PLUS' ,N'iPhone' ,N'IPHONE 8 PLUS'),
(N'iPhone' ,N'IPHONE AIR' ,N'iPhone' ,N'IPHONE AIR'),
(N'iPhone' ,N'IPHONE BEST' ,N'iPhone' ,N'IPHONE BEST'),
(N'iPhone' ,N'IPHONE BETTER' ,N'iPhone' ,N'IPHONE BETTER'),
(N'iPhone' ,N'IPHONE GOOD' ,N'iPhone' ,N'IPHONE GOOD'),
(N'iPhone' ,N'IPHONE PROMO CODE' ,N'iPhone' ,N'IPHONE PROMO CODE'),
(N'iPhone' ,N'IPHONE SE' ,N'iPhone' ,N'IPHONE SE'),
(N'iPhone' ,N'IPHONE X' ,N'iPhone' ,N'IPHONE X'),
(N'iPhone' ,N'IPHONE XR' ,N'iPhone' ,N'IPHONE XR'),
(N'iPhone' ,N'IPHONE XS' ,N'iPhone' ,N'IPHONE XS'),
(N'iPhone' ,N'IPHONE XS MAX' ,N'iPhone' ,N'IPHONE XS MAX'),
(N'iPhone' ,N'PROMOTION CODE' ,N'iPhone' ,N'PROMOTION CODE'),
(N'iPod' ,N'IPOD CLASSIC' ,N'iPod' ,N'IPOD CLASSIC'),
(N'iPod' ,N'IPOD NANO' ,N'iPod' ,N'IPOD NANO'),
(N'iPod' ,N'IPOD SHUFFLE' ,N'iPod' ,N'IPOD SHUFFLE'),
(N'iPod' ,N'IPOD TOUCH' ,N'iPod' ,N'IPOD TOUCH'),
(N'IT Accessories' ,N'NULL' ,N'Accessory' ,N'NULL'),
(N'IT Accessories' ,N'-' ,N'Accessory' ,N'-'),
(N'IT Accessories' ,N'**' ,N'Accessory' ,N'**'),
(N'IT Accessories' ,N'.' ,N'Accessory' ,N'.'),
(N'IT Accessories' ,N'0' ,N'Accessory' ,N'0'),
(N'IT Accessories' ,N'1' ,N'Accessory' ,N'1'),
(N'IT Accessories' ,N'ADAPTERS' ,N'Accessory' ,N'ADAPTERS'),
(N'IT Accessories' ,N'ADAPTOR' ,N'Accessory' ,N'ADAPTOR'),
(N'IT Accessories' ,N'BATTERIES' ,N'Accessory' ,N'BATTERIES'),
(N'IT Accessories' ,N'BATTERY' ,N'Accessory' ,N'BATTERY'),
(N'IT Accessories' ,N'BLUETOOTH' ,N'Accessory' ,N'BLUETOOTH'),
(N'IT Accessories' ,N'CABLE' ,N'Accessory' ,N'CABLE'),
(N'IT Accessories' ,N'CARD READER & USB HUB' ,N'Accessory' ,N'CARD READER & USB HUB'),
(N'IT Accessories' ,N'CARD READER/USB HUB' ,N'Accessory' ,N'CARD READER/USB HUB'),
(N'IT Accessories' ,N'CLEANER' ,N'Accessory' ,N'CLEANER'),
(N'IT Accessories' ,N'CLOCK' ,N'Accessory' ,N'CLOCK'),
(N'IT Accessories' ,N'COOLER' ,N'Accessory' ,N'COOLER'),
(N'IT Accessories' ,N'DISC' ,N'Accessory' ,N'DISC'),
(N'IT Accessories' ,N'ENCLOSURE' ,N'Accessory' ,N'ENCLOSURE'),
(N'IT Accessories' ,N'ETC' ,N'Accessory' ,N'ETC'),
(N'IT Accessories' ,N'FURNITURE' ,N'Accessory' ,N'FURNITURE'),
(N'IT Accessories' ,N'GADGET' ,N'Accessory' ,N'GADGET'),
(N'IT Accessories' ,N'HEADPHONE' ,N'Accessory' ,N'HEADPHONE'),
(N'IT Accessories' ,N'HUB USB' ,N'Accessory' ,N'HUB USB'),
(N'IT Accessories' ,N'JOY PAD' ,N'Accessory' ,N'JOY PAD'),
(N'IT Accessories' ,N'JOY PAD & MOUSE PAD & MIC' ,N'Accessory' ,N'JOY PAD & MOUSE PAD & MIC'),
(N'IT Accessories' ,N'LED LIGHT' ,N'Accessory' ,N'LED LIGHT'),
(N'IT Accessories' ,N'MICROPHONE' ,N'Accessory' ,N'MICROPHONE'),
(N'IT Accessories' ,N'MOBILE STRAP' ,N'Accessory' ,N'MOBILE STRAP'),
(N'IT Accessories' ,N'MOUSE' ,N'Accessory' ,N'MOUSE'),
(N'IT Accessories' ,N'MOUSE PAD' ,N'Accessory' ,N'MOUSE PAD'),
(N'IT Accessories' ,N'NOTEBOOK ADAPTER' ,N'Accessory' ,N'NOTEBOOK ADAPTER'),
(N'IT Accessories' ,N'NOTEPAL NOTEBOOK' ,N'Accessory' ,N'NOTEPAL NOTEBOOK'),
(N'IT Accessories' ,N'PAD' ,N'Accessory' ,N'PAD'),
(N'IT Accessories' ,N'PAPER' ,N'Accessory' ,N'PAPER'),
(N'IT Accessories' ,N'PLUG' ,N'Accessory' ,N'PLUG'),
(N'IT Accessories' ,N'POINTER' ,N'Accessory' ,N'POINTER'),
(N'IT Accessories' ,N'PROTECTION' ,N'Accessory' ,N'PROTECTION'),
(N'IT Accessories' ,N'ROCK' ,N'Accessory' ,N'ROCK'),
(N'IT Accessories' ,N'SECURITY' ,N'Accessory' ,N'SECURITY'),
(N'IT Accessories' ,N'STAND' ,N'Accessory' ,N'STAND'),
(N'IT Accessories' ,N'STAND AND ARM' ,N'Accessory' ,N'STAND AND ARM'),
(N'IT Accessories' ,N'STAND OR PAD' ,N'Accessory' ,N'STAND OR PAD'),
(N'IT Accessories' ,N'STATIONARY' ,N'Accessory' ,N'STATIONARY'),
(N'IT Accessories' ,N'TABLE' ,N'Accessory' ,N'TABLE'),
(N'IT Accessories' ,N'TABLET' ,N'Accessory' ,N'TABLET'),
(N'IT Accessories' ,N'TV ACCESSORIES' ,N'Accessory' ,N'TV ACCESSORIES'),
(N'IT Accessories' ,N'TV TUNER' ,N'Accessory' ,N'TV TUNER'),
(N'IT Accessories' ,N'TY' ,N'Accessory' ,N'TY'),
(N'IT Accessories' ,N'UNIVERSAL ADAPTER' ,N'Accessory' ,N'UNIVERSAL ADAPTER'),
(N'IT Accessories' ,N'USB ADAPTER' ,N'Accessory' ,N'USB ADAPTER'),
(N'IT Accessories' ,N'USB-A ACCESSORY' ,N'Accessory' ,N'USB-A ACCESSORY'),
(N'IT Accessories' ,N'USB-C ACCESSORY' ,N'Accessory' ,N'USB-C ACCESSORY'),
(N'IT Accessories' ,N'WALL MOUNT' ,N'Accessory' ,N'WALL MOUNT'),
(N'IT Accessories' ,N'WEBCAM' ,N'Accessory' ,N'WEBCAM'),
(N'IT Accessories' ,N'X' ,N'Accessory' ,N'X'),
(N'IT Accessories' ,N'XX' ,N'Accessory' ,N'XX'),
(N'Keyboard' ,N'NULL' ,N'Keyboard' ,N'NULL'),
(N'Keyboard' ,N'BLUETOOTH KEYBOARD' ,N'Keyboard' ,N'BLUETOOTH KEYBOARD'),
(N'Keyboard' ,N'ETC' ,N'Keyboard' ,N'ETC'),
(N'Keyboard' ,N'KEYBOARD' ,N'Keyboard' ,N'KEYBOARD'),
(N'Keyboard' ,N'MP3' ,N'Keyboard' ,N'MP3'),
(N'Keyboard' ,N'MP3/MP4' ,N'Keyboard' ,N'MP3/MP4'),
(N'Keyboard' ,N'RADIO RECORDER' ,N'Keyboard' ,N'RADIO RECORDER'),
(N'Keyboard' ,N'WIRED KEYBOARD' ,N'Keyboard' ,N'WIRED KEYBOARD'),
(N'Keyboard' ,N'WIRELESS KEYBOARD' ,N'Keyboard' ,N'WIRELESS KEYBOARD'),
(N'Mac' ,N'CTO' ,N'Mac' ,N'CTO'),
(N'Mac' ,N'DISPLAY' ,N'Mac' ,N'DISPLAY'),
(N'Mac' ,N'IMAC' ,N'Mac' ,N'IMAC'),
(N'Mac' ,N'IMAC PRO' ,N'Mac' ,N'IMAC PRO'),
(N'Mac' ,N'MAC ACCESSORY' ,N'Mac' ,N'MAC ACCESSORY'),
(N'Mac' ,N'MAC MINI' ,N'Mac' ,N'MAC MINI'),
(N'Mac' ,N'MAC PRO' ,N'Mac' ,N'MAC PRO'),
(N'Mac' ,N'MAC STUDIO' ,N'Mac' ,N'MAC STUDIO'),
(N'Mac' ,N'MACBOOK' ,N'Mac' ,N'MACBOOK'),
(N'Mac' ,N'MACBOOK AIR' ,N'Mac' ,N'MACBOOK AIR'),
(N'Mac' ,N'MACBOOK NEO' ,N'Mac' ,N'MACBOOK NEO'),
(N'Mac' ,N'MACBOOK PRO' ,N'Mac' ,N'MACBOOK PRO'),
(N'Mac' ,N'MACBOOK PRO RETINA' ,N'Mac' ,N'MACBOOK PRO RETINA'),
(N'Mac' ,N'PRO DISPLAY XDR' ,N'Mac' ,N'PRO DISPLAY XDR'),
(N'Mac' ,N'PROMOTION CODE' ,N'Mac' ,N'PROMOTION CODE'),
(N'Mac' ,N'PROMOTION CODE FOR MAC' ,N'Mac' ,N'PROMOTION CODE FOR MAC'),
(N'Mainboard' ,N'NULL' ,N'Mainboard' ,N'NULL'),
(N'Mainboard' ,N'-' ,N'Mainboard' ,N'-'),
(N'Mainboard' ,N'AMD' ,N'Mainboard' ,N'AMD'),
(N'Mainboard' ,N'CLS' ,N'Mainboard' ,N'CLS'),
(N'Mainboard' ,N'CPU ACCESSORY' ,N'Mainboard' ,N'CPU ACCESSORY'),
(N'Mainboard' ,N'DEMO' ,N'Mainboard' ,N'DEMO'),
(N'Mainboard' ,N'ETC' ,N'Mainboard' ,N'ETC'),
(N'Mainboard' ,N'INTEL' ,N'Mainboard' ,N'INTEL'),
(N'Mainboard' ,N'IPHONE5 CASE' ,N'Mainboard' ,N'IPHONE5 CASE'),
(N'Mainboard' ,N'IPOD/IPHONE ACCESSORY' ,N'Mainboard' ,N'IPOD/IPHONE ACCESSORY'),
(N'Mainboard' ,N'LEGACY' ,N'Mainboard' ,N'LEGACY'),
(N'Mainboard' ,N'MB SOCKET AMD AM3+' ,N'Mainboard' ,N'MB SOCKET AMD AM3+'),
(N'Mainboard' ,N'MB SOCKET AMD AM4' ,N'Mainboard' ,N'MB SOCKET AMD AM4'),
(N'Mainboard' ,N'MB SOCKET AMD AM5' ,N'Mainboard' ,N'MB SOCKET AMD AM5'),
(N'Mainboard' ,N'MB SOCKET AMD FM2+' ,N'Mainboard' ,N'MB SOCKET AMD FM2+'),
(N'Mainboard' ,N'MB SOCKET AMD SWRX8' ,N'Mainboard' ,N'MB SOCKET AMD SWRX8'),
(N'Mainboard' ,N'MB SOCKET AMD TRX40' ,N'Mainboard' ,N'MB SOCKET AMD TRX40'),
(N'Mainboard' ,N'MB SOCKET AMD TRX50' ,N'Mainboard' ,N'MB SOCKET AMD TRX50'),
(N'Mainboard' ,N'MB SOCKET LGA-1150' ,N'Mainboard' ,N'MB SOCKET LGA-1150'),
(N'Mainboard' ,N'MB SOCKET LGA-1151' ,N'Mainboard' ,N'MB SOCKET LGA-1151'),
(N'Mainboard' ,N'MB SOCKET LGA-1155' ,N'Mainboard' ,N'MB SOCKET LGA-1155'),
(N'Mainboard' ,N'MB SOCKET LGA-1200' ,N'Mainboard' ,N'MB SOCKET LGA-1200'),
(N'Mainboard' ,N'MB SOCKET LGA-1700' ,N'Mainboard' ,N'MB SOCKET LGA-1700'),
(N'Mainboard' ,N'MB SOCKET LGA-1851' ,N'Mainboard' ,N'MB SOCKET LGA-1851'),
(N'Mainboard' ,N'MB SOCKET LGA-2011-3' ,N'Mainboard' ,N'MB SOCKET LGA-2011-3'),
(N'Mainboard' ,N'MB SOCKET LGA-2066' ,N'Mainboard' ,N'MB SOCKET LGA-2066'),
(N'Mainboard' ,N'SOCKET AMD AM4' ,N'Mainboard' ,N'SOCKET AMD AM4'),
(N'Mainboard' ,N'SOCKET LGA-1200' ,N'Mainboard' ,N'SOCKET LGA-1200'),
(N'Mainboard' ,N'SOCKET LGA-2066' ,N'Mainboard' ,N'SOCKET LGA-2066'),
(N'Marketing Promotion' ,N'APPLE WORLD CUP CASE' ,N'Marketing Promotion' ,N'APPLE WORLD CUP CASE'),
(N'Marketing Promotion' ,N'PREMIUM FOR ISTUDIO DAY' ,N'Marketing Promotion' ,N'PREMIUM FOR ISTUDIO DAY'),
(N'Microphone' ,N'MICROPHONE' ,N'Microphone' ,N'MICROPHONE'),
(N'Microphone' ,N'STREAMING MICROPHONE' ,N'Microphone' ,N'STREAMING MICROPHONE'),
(N'Mobile and Tablet Accessory' ,N'ACCESSORY KIT' ,N'Accessory' ,N'ACCESSORY KIT'),
(N'Mobile and Tablet Accessory' ,N'BEBE PHONE' ,N' Accessory' ,N'BEBE PHONE'),
(N'Mobile and Tablet Accessory' ,N'CAR HOLDER MOBILE AND TABLET' ,N' Accessory' ,N'CAR HOLDER MOBILE AND TABLET'),
(N'Mobile and Tablet Accessory' ,N'SELFIE STICK' ,N'Accessory' ,N'SELFIE STICK'),
(N'Mobile and Tablet Accessory' ,N'STAND MOBILE AND TABLET' ,N'Accessory' ,N'STAND MOBILE AND TABLET'),
(N'Mobile Cable' ,N'NULL' ,N'Mobile Cable' ,N'NULL'),
(N'Mobile Cable' ,N'ACCESSORY' ,N'Mobile Cable' ,N'ACCESSORY'),
(N'Mobile Cable' ,N'ADAPTER' ,N'Mobile Cable' ,N'ADAPTER'),
(N'Mobile Cable' ,N'BEBE PHONE' ,N'Mobile Cable' ,N'BEBE PHONE'),
(N'Mobile Cable' ,N'CABLE' ,N'Mobile Cable' ,N'CABLE'),
(N'Mobile Cable' ,N'CABLES & INERCONNECTS' ,N'Mobile Cable' ,N'CABLES & INERCONNECTS'),
(N'Mobile Cable' ,N'CARD READER & USB HUB' ,N'Mobile Cable' ,N'CARD READER & USB HUB'),
(N'Mobile Cable' ,N'CONNECTOR' ,N'Mobile Cable' ,N'CONNECTOR'),
(N'Mobile Cable' ,N'DC POWER BACKUP' ,N'Mobile Cable' ,N'DC POWER BACKUP'),
(N'Mobile Cable' ,N'ETC' ,N'Mobile Cable' ,N'ETC'),
(N'Mobile Cable' ,N'LIGHTNING' ,N'Mobile Cable' ,N'LIGHTNING'),
(N'Mobile Cable' ,N'MAEWANG MOBILE CABLE' ,N'Mobile Cable' ,N'MAEWANG MOBILE CABLE'),
(N'Mobile Cable' ,N'MOBILE USB CABLE' ,N'Mobile Cable' ,N'MOBILE USB CABLE'),
(N'Mobile Cable' ,N'PLUG' ,N'Mobile Cable' ,N'PLUG'),
(N'Mobile Cable' ,N'VIDEO & AUDIO CABLE' ,N'Mobile Cable' ,N'VIDEO & AUDIO CABLE'),
(N'Mobile Cable' ,N'WIRELESS' ,N'Mobile Cable' ,N'WIRELESS'),
(N'Monitor' ,N'NULL' ,N'Monitor' ,N'NULL'),
(N'Monitor' ,N'CRT' ,N'Monitor' ,N'CRT'),
(N'Monitor' ,N'CURVE' ,N'Monitor' ,N'CURVE'),
(N'Monitor' ,N'ETC' ,N'Monitor' ,N'ETC'),
(N'Monitor' ,N'GAMING MONITOR' ,N'Monitor' ,N'GAMING MONITOR'),
(N'Monitor' ,N'IPS' ,N'Monitor' ,N'IPS'),
(N'Monitor' ,N'LCD' ,N'Monitor' ,N'LCD'),
(N'Monitor' ,N'LCD 3D' ,N'Monitor' ,N'LCD 3D'),
(N'Monitor' ,N'LCD TV' ,N'Monitor' ,N'LCD TV'),
(N'Monitor' ,N'LED' ,N'Monitor' ,N'LED'),
(N'Monitor' ,N'MONITOR TV' ,N'Monitor' ,N'MONITOR TV'),
(N'Monitor' ,N'OLED' ,N'Monitor' ,N'OLED'),
(N'Monitor' ,N'PLASMA TV' ,N'Monitor' ,N'PLASMA TV'),
(N'Monitor' ,N'VA PANEL' ,N'Monitor' ,N'VA PANEL'),
(N'Mouse' ,N'NULL' ,N'Mouse' ,N'NULL'),
(N'Mouse' ,N'ACCESSORY' ,N'Mouse' ,N'ACCESSORY'),
(N'Mouse' ,N'MOUSE' ,N'Mouse' ,N'MOUSE'),
(N'Mouse' ,N'WIRED MOUSE' ,N'Mouse' ,N'WIRED MOUSE'),
(N'Mouse' ,N'WIRELESS MOUSE' ,N'Mouse' ,N'WIRELESS MOUSE'),
(N'Mouse & Keyboards' ,N'NULL' ,N'Mouse & Keyboards' ,N'NULL'),
(N'Mouse & Keyboards' ,N'.' ,N'Mouse & Keyboards' ,N'.'),
(N'Mouse & Keyboards' ,N'ETC' ,N'Mouse & Keyboards' ,N'ETC'),
(N'Mouse & Keyboards' ,N'KEYBOARD' ,N'Mouse & Keyboards' ,N'KEYBOARD'),
(N'Mouse & Keyboards' ,N'KEYBOARDS' ,N'Mouse & Keyboards' ,N'KEYBOARDS'),
(N'Mouse & Keyboards' ,N'KEYBORAD' ,N'Mouse & Keyboards' ,N'KEYBORAD'),
(N'Mouse & Keyboards' ,N'MOUSE' ,N'Mouse & Keyboards' ,N'MOUSE'),
(N'Mouse & Keyboards' ,N'MOUSE & KEYBOARDS' ,N'Mouse & Keyboards' ,N'MOUSE & KEYBOARDS'),
(N'Mouse & Keyboards' ,N'MOUSE+KEYBOARD' ,N'Mouse & Keyboards' ,N'MOUSE+KEYBOARD'),
(N'Mouse & Keyboards' ,N'MOUSEPAD' ,N'Mouse & Keyboards' ,N'MOUSEPAD'),
(N'Mouse & Keyboards' ,N'NUMERIC' ,N'Mouse & Keyboards' ,N'NUMERIC'),
(N'Mouse & Keyboards' ,N'WEBCAM' ,N'Mouse & Keyboards' ,N'WEBCAM'),
(N'Mouse & Keyboards' ,N'WIRED MOUSE & KEYBOARD' ,N'Mouse & Keyboards' ,N'WIRED MOUSE & KEYBOARD'),
(N'Mouse & Keyboards' ,N'WIRELESS MOUSE & KEYBOARD' ,N'Mouse & Keyboards' ,N'WIRELESS MOUSE & KEYBOARD'),
(N'NAS' ,N'1 BAY' ,N'NAS' ,N'1 BAY'),
(N'NAS' ,N'2 BAY' ,N'NAS' ,N'2 BAY'),
(N'NAS' ,N'4 BAY' ,N'NAS' ,N'4 BAY'),
(N'NAS' ,N'6 BAY' ,N'NAS' ,N'6 BAY'),
(N'Netbook' ,N'NULL' ,N'Notebook' ,N'Standard Notebook'),
(N'Netbook' ,N'10' ,N'Notebook' ,N'Standard Notebook'),
(N'Netbook' ,N'11' ,N'Notebook' ,N'Standard Notebook'),
(N'Netbook' ,N'8.9' ,N'Notebook' ,N'Standard Notebook'),
(N'Netbook' ,N'AMD' ,N'Notebook' ,N'Standard Notebook'),
(N'Netbook' ,N'ATOM' ,N'Notebook' ,N'Standard Notebook'),
(N'Netbook' ,N'INTEL' ,N'Notebook' ,N'Standard Notebook'),
(N'Netbook' ,N'X' ,N'Notebook' ,N'Standard Notebook'),
(N'Network' ,N'NULL' ,N'Network' ,N'NULL'),
(N'Network' ,N'ACCESS POINT' ,N'Network' ,N'ACCESS POINT'),
(N'Network' ,N'AIR CARD' ,N'Network' ,N'AIR CARD'),
(N'Network' ,N'ATENNA' ,N'Network' ,N'ATENNA'),
(N'Network' ,N'CLS' ,N'Network' ,N'CLS'),
(N'Network' ,N'COMMERCIAL NETWORK' ,N'Network' ,N'COMMERCIAL NETWORK'),
(N'Network' ,N'DIGITAL BOX' ,N'Network' ,N'DIGITAL BOX'),
(N'Network' ,N'ETC' ,N'Network' ,N'ETC'),
(N'Network' ,N'GAMING NETWORK' ,N'Network' ,N'GAMING NETWORK'),
(N'Network' ,N'GPS' ,N'Network' ,N'GPS'),
(N'Network' ,N'HUB' ,N'Network' ,N'HUB'),
(N'Network' ,N'IPCAMERA' ,N'Network' ,N'IPCAMERA'),
(N'Network' ,N'LAN' ,N'Network' ,N'LAN'),
(N'Network' ,N'LAN CARD' ,N'Network' ,N'LAN CARD'),
(N'Network' ,N'LOAD BALANCE' ,N'Network' ,N'LOAD BALANCE'),
(N'Network' ,N'MESH WI-FI' ,N'Network' ,N'MESH WI-FI'),
(N'Network' ,N'MOBILE ROUTER' ,N'Network' ,N'MOBILE ROUTER'),
(N'Network' ,N'MODEM ROUTER' ,N'Network' ,N'MODEM ROUTER'),
(N'Network' ,N'NAS' ,N'Network' ,N'NAS'),
(N'Network' ,N'NETWORK' ,N'Network' ,N'NETWORK'),
(N'Network' ,N'NETWORK ACCESSORIES' ,N'Network' ,N'NETWORK ACCESSORIES'),
(N'Network' ,N'NETWORK ADAPTER' ,N'Network' ,N'NETWORK ADAPTER'),
(N'Network' ,N'NETWORK HUB & SWITCH' ,N'Network' ,N'NETWORK HUB & SWITCH'),
(N'Network' ,N'PCI WIRELESS' ,N'Network' ,N'PCI WIRELESS'),
(N'Network' ,N'POCKET WI-FI' ,N'Network' ,N'POCKET WI-FI'),
(N'Network' ,N'POWER LINE' ,N'Network' ,N'POWER LINE'),
(N'Network' ,N'PREMIUM' ,N'Network' ,N'PREMIUM'),
(N'Network' ,N'PREMIUM NETWORK' ,N'Network' ,N'PREMIUM NETWORK'),
(N'Network' ,N'PRINT SERVER' ,N'Network' ,N'PRINT SERVER'),
(N'Network' ,N'PROMOTION' ,N'Network' ,N'PROMOTION'),
(N'Network' ,N'RANGE EXTENDER' ,N'Network' ,N'RANGE EXTENDER'),
(N'Network' ,N'ROUTER' ,N'Network' ,N'ROUTER'),
(N'Network' ,N'ROUTER & ACCESS POINT' ,N'Network' ,N'ROUTER & ACCESS POINT'),
(N'Network' ,N'ROUTER WIRELESS' ,N'Network' ,N'ROUTER WIRELESS'),
(N'Network' ,N'ROUTER WIRELESS ALL IN ONE' ,N'Network' ,N'ROUTER WIRELESS ALL IN ONE'),
(N'Network' ,N'SERVER' ,N'Network' ,N'SERVER'),
(N'Network' ,N'SIM' ,N'Network' ,N'SIM'),
(N'Network' ,N'SMB NETWORK' ,N'Network' ,N'SMB NETWORK'),
(N'Network' ,N'SWITCHING HUB' ,N'Network' ,N'SWITCHING HUB'),
(N'Network' ,N'SWITCHING HUB GIGABIT' ,N'Network' ,N'SWITCHING HUB GIGABIT'),
(N'Network' ,N'USB WI-FI ADAPTOR' ,N'Network' ,N'USB WI-FI ADAPTOR'),
(N'Network' ,N'USB WIRELESS' ,N'Network' ,N'USB WIRELESS'),
(N'Network' ,N'USB WIRELESS ADAPTER' ,N'Network' ,N'USB WIRELESS ADAPTER'),
(N'Network' ,N'WIRED NETWORK' ,N'Network' ,N'WIRED NETWORK'),
(N'Network' ,N'WIRELESS' ,N'Network' ,N'WIRELESS'),
(N'Network' ,N'WIRELESS ADAPTOR' ,N'Network' ,N'WIRELESS ADAPTOR'),
(N'Non Inventory' ,N'NULL' ,N'Non Inventory' ,N'NULL'),
(N'Non Inventory' ,N'BNB' ,N'Non Inventory' ,N'BNB'),
(N'Non Inventory' ,N'NON TOUCH' ,N'Non Inventory' ,N'NON TOUCH'),
(N'Non Inventory' ,N'OTHER' ,N'Non Inventory' ,N'OTHER'),
(N'Non Inventory' ,N'TOUCH' ,N'Non Inventory' ,N'TOUCH'),
(N'Notebook' ,N'NULL' ,N'Notebook' ,N'Standard Notebook'),
(N'Notebook' ,N'2-IN-1 NOTEBOOK' ,N'Notebook' ,N'Standard Notebook'),
(N'Notebook' ,N'ACER NOTEBOOK' ,N'Notebook' ,N'Standard Notebook'),
(N'Notebook' ,N'AMD' ,N'Notebook' ,N'Standard Notebook'),
(N'Notebook' ,N'ASUS NOTEBOOK' ,N'Notebook' ,N'Standard Notebook'),
(N'Notebook' ,N'DELL NOTEBOOK' ,N'Notebook' ,N'Standard Notebook'),
(N'Notebook' ,N'GAMING NOTEBOOK' ,N'Notebook' ,N'Standard Notebook'),
(N'Notebook' ,N'HP NOTEBOOK' ,N'Notebook' ,N'Standard Notebook'),
(N'Notebook' ,N'HUAWEI NOTEBOOK' ,N'Notebook' ,N'Standard Notebook'),
(N'Notebook' ,N'INTEL' ,N'Notebook' ,N'Standard Notebook'),
(N'Notebook' ,N'LENOVO NOTEBOOK' ,N'Notebook' ,N'Standard Notebook'),
(N'Notebook' ,N'MSI NOTEBOOK' ,N'Notebook' ,N'Standard Notebook'),
(N'Notebook' ,N'NOTEBOOK' ,N'Notebook' ,N'Standard Notebook'),
(N'Notebook' ,N'REALME NOTEBOOK' ,N'Notebook' ,N'Standard Notebook'),
(N'Notebook' ,N'SAMSUNG NOTEBOOK' ,N'Notebook' ,N'Standard Notebook'),
(N'Notebook' ,N'THIN-LIGHT NOTEBOOK' ,N'Notebook' ,N'Standard Notebook'),
(N'Notebook' ,N'TOSHIBA NOTEBOOK' ,N'Notebook' ,N'Standard Notebook'),
(N'Notebook' ,N'XX' ,N'Notebook' ,N'Standard Notebook'),
(N'Notebook Demo' ,N'NOTEBOOK DEMO' ,N'Notebook' ,N'Standard Notebook'),
(N'Optical Drive' ,N'NULL' ,N'Optical Drive' ,N'NULL'),
(N'Optical Drive' ,N'BLU-RAY' ,N'Optical Drive' ,N'BLU-RAY'),
(N'Optical Drive' ,N'CD PLAYER' ,N'Optical Drive' ,N'CD PLAYER'),
(N'Optical Drive' ,N'CD ROM' ,N'Optical Drive' ,N'CD ROM'),
(N'Optical Drive' ,N'CDROM' ,N'Optical Drive' ,N'CDROM'),
(N'Optical Drive' ,N'CD-RW' ,N'Optical Drive' ,N'CD-RW'),
(N'Optical Drive' ,N'COMBO' ,N'Optical Drive' ,N'COMBO'),
(N'Optical Drive' ,N'DVD' ,N'Optical Drive' ,N'DVD'),
(N'Optical Drive' ,N'ETC' ,N'Optical Drive' ,N'ETC'),
(N'Optical Drive' ,N'EXTERNAL' ,N'Optical Drive' ,N'EXTERNAL'),
(N'Optical Drive' ,N'INTERNAL' ,N'Optical Drive' ,N'INTERNAL'),
(N'Optical Drive' ,N'MEDIA PLAYER' ,N'Optical Drive' ,N'MEDIA PLAYER'),
(N'Outdoor Activities' ,N'ACTION CAMERA' ,N'Outdoor Activities' ,N'ACTION CAMERA'),
(N'Outdoor Activities' ,N'ACTION CAMERA ACCESSORIES' ,N'Outdoor Activities' ,N'ACTION CAMERA ACCESSORIES'),
(N'Outdoor Activities' ,N'DRONE' ,N'Outdoor Activities' ,N'DRONE'),
(N'Outdoor Activities' ,N'DRONE ACCESSORIES' ,N'Outdoor Activities' ,N'DRONE ACCESSORIES'),
(N'Outdoor Activities' ,N'ELECTRIC SCOOTER AND BICYCLE' ,N'Outdoor Activities' ,N'ELECTRIC SCOOTER AND BICYCLE'),
(N'Outdoor Activities' ,N'OUTDOOR ACTIVITIES ACCESSORIES' ,N'Outdoor Activities' ,N'OUTDOOR ACTIVITIES ACCESSORIES'),
(N'Outdoor Activities' ,N'SURFSKATE' ,N'Outdoor Activities' ,N'SURFSKATE'),
(N'Outdoor Activities' ,N'WATER SPORT' ,N'Outdoor Activities' ,N'WATER SPORT'),
(N'Power Bank' ,N'BATTERY' ,N'Power Bank' ,N'BATTERY'),
(N'Power Bank' ,N'BIG MOBILE' ,N'Power Bank' ,N'BIG MOBILE'),
(N'Power Bank' ,N'MAGNETIC MAGSAFE' ,N'Power Bank' ,N'MAGNETIC MAGSAFE'),
(N'Power Bank' ,N'NORMAL' ,N'Power Bank' ,N'NORMAL'),
(N'Power Bank' ,N'POWER BANK' ,N'Power Bank' ,N'POWER BANK'),
(N'Power Bank' ,N'POWER CASE' ,N'Power Bank' ,N'POWER CASE'),
(N'Power Supply' ,N'POWER SUPPLY' ,N'Power Supply' ,N'POWER SUPPLY'),
(N'Premium' ,N'PREMIUM' ,N'Premium' ,N'PREMIUM'),
(N'Premium' ,N'PREMIUM BTB' ,N'Premium' ,N'PREMIUM BTB'),
(N'Premium' ,N'PREMIUM DESKTOP' ,N'Premium' ,N'PREMIUM DESKTOP'),
(N'Premium' ,N'PREMIUM DIY' ,N'Premium' ,N'PREMIUM DIY'),
(N'Premium Notebook' ,N'PREMIUM BRAND' ,N'Notebook' ,N'Premium Notebook'),
(N'Premium Notebook' ,N'PREMIUM NOTEBOOK' ,N'Notebook' ,N'Premium Notebook'),
(N'Premium Notebook' ,N'PRENB-ACC' ,N'Notebook' ,N'Premium Notebook'),
(N'Premium Notebook' ,N'PRENB-BAGBACKPACK' ,N'Notebook' ,N'Premium Notebook'),
(N'Premium Notebook' ,N'PRENB-HDD' ,N'Notebook' ,N'Premium Notebook'),
(N'Premium Notebook' ,N'PRENB-MEDIA' ,N'Notebook' ,N'Premium Notebook'),
(N'Premium Notebook' ,N'PRENB-MOUSE' ,N'Notebook' ,N'Premium Notebook'),
(N'Premium Notebook' ,N'PRENB-ODD' ,N'Notebook' ,N'Premium Notebook'),
(N'Premium Notebook' ,N'PRENB-OTHER' ,N'Notebook' ,N'Premium Notebook'),
(N'Premium Notebook' ,N'PRENB-RAM NB' ,N'Notebook' ,N'Premium Notebook'),
(N'Premium Notebook' ,N'PRENB-RAM PC' ,N'Notebook' ,N'Premium Notebook'),
(N'Premium Notebook' ,N'PRENB-SOFTCASE' ,N'Notebook' ,N'Premium Notebook'),
(N'Premium Notebook' ,N'PRENB-SPEAKER' ,N'Notebook' ,N'Premium Notebook'),
(N'Premium Smartphone' ,N'ACCESSORY DIGITAL CAMERA' ,N'Accessory' ,N'ACCESSORY DIGITAL CAMERA'),
(N'Premium Smartphone' ,N'ACCESSORY SMARTPHONE' ,N'Accessory' ,N'ACCESSORY SMARTPHONE'),
(N'Premium Smartphone' ,N'LEGACY' ,N'Accessory' ,N'LEGACY'),
(N'Premium Smartphone' ,N'PREMIUM BRAND' ,N'Premium Smartphone' ,N'PREMIUM BRAND'),
(N'Premium Smartphone' ,N'PREMIUM DIGITAL CAMERA' ,N'Premium Smartphone' ,N'PREMIUM DIGITAL CAMERA'),
(N'Premium Smartphone' ,N'PREMIUM OTHER' ,N'Premium Smartphone' ,N'PREMIUM OTHER'),
(N'Premium Smartphone' ,N'PREMIUM SMARTPHONE' ,N'Premium Smartphone' ,N'PREMIUM SMARTPHONE'),
(N'Premium Smartphone' ,N'SAMSUNG PREMIUM' ,N'Premium Smartphone' ,N'SAMSUNG PREMIUM'),
(N'Premium Smartphone' ,N'SPEAKER' ,N'Premium Smartphone' ,N'SPEAKER'),
(N'Premium Tablet' ,N'PREMIUM TABLET' ,N'Premium Tablet' ,N'PREMIUM TABLET'),
(N'Premium Tablet' ,N'SURAFACE PROMO CODE' ,N'Premium Tablet' ,N'SURAFACE PROMO CODE'),
(N'Printer' ,N'NULL' ,N'Printer' ,N'NULL'),
(N'Printer' ,N'3D PRINTER' ,N'Printer' ,N'3D PRINTER'),
(N'Printer' ,N'ALL-IN-ONE' ,N'Printer' ,N'ALL-IN-ONE'),
(N'Printer' ,N'CATRIDGE' ,N'Printer' ,N'CATRIDGE'),
(N'Printer' ,N'DOT MATRIX' ,N'Printer' ,N'DOT MATRIX'),
(N'Printer' ,N'DOT MATRIX PRINTER' ,N'Printer' ,N'DOT MATRIX PRINTER'),
(N'Printer' ,N'ETC' ,N'Printer' ,N'ETC'),
(N'Printer' ,N'INK TANK' ,N'Printer' ,N'INK TANK'),
(N'Printer' ,N'INK TANK PRINTER' ,N'Printer' ,N'INK TANK PRINTER'),
(N'Printer' ,N'INK/CARTRIDGE' ,N'Printer' ,N'INK/CARTRIDGE'),
(N'Printer' ,N'INKJET' ,N'Printer' ,N'INKJET'),
(N'Printer' ,N'INKJET PRINTER' ,N'Printer' ,N'INKJET PRINTER'),
(N'Printer' ,N'LABEL AND RECEIPT' ,N'Printer' ,N'LABEL AND RECEIPT'),
(N'Printer' ,N'LASER PRINTER' ,N'Printer' ,N'LASER PRINTER'),
(N'Printer' ,N'LASERJET' ,N'Printer' ,N'LASERJET'),
(N'Printer' ,N'LESERJET' ,N'Printer' ,N'LESERJET'),
(N'Printer' ,N'MULTIFUNCTION INK TANK' ,N'Printer' ,N'MULTIFUNCTION INK TANK'),
(N'Printer' ,N'MULTIFUNCTION INKJET' ,N'Printer' ,N'MULTIFUNCTION INKJET'),
(N'Printer' ,N'MULTIFUNCTION INKJET PRINTER' ,N'Printer' ,N'MULTIFUNCTION INKJET PRINTER'),
(N'Printer' ,N'MULTIFUNCTION LASERJET' ,N'Printer' ,N'MULTIFUNCTION LASERJET'),
(N'Printer' ,N'OFFICE PRINTER' ,N'Printer' ,N'OFFICE PRINTER'),
(N'Printer' ,N'PAPER' ,N'Printer' ,N'PAPER'),
(N'Printer' ,N'PHOTO PRINTER' ,N'Printer' ,N'PHOTO PRINTER'),
(N'Printer' ,N'PREMIUM' ,N'Printer' ,N'PREMIUM'),
(N'Printer' ,N'PREMIUM PRINTER' ,N'Printer' ,N'PREMIUM PRINTER'),
(N'Printer' ,N'PRINTER' ,N'Printer' ,N'PRINTER'),
(N'Printer' ,N'PRINTER INK TANK' ,N'Printer' ,N'PRINTER INK TANK'),
(N'Printer' ,N'PRINTER INKJET' ,N'Printer' ,N'PRINTER INKJET'),
(N'Printer' ,N'PRINTER LAZER' ,N'Printer' ,N'PRINTER LAZER'),
(N'Printer' ,N'PRINTER MULTIFUNCTION INKJET' ,N'Printer' ,N'PRINTER MULTIFUNCTION INKJET'),
(N'Printer' ,N'PRINTER PHOTO' ,N'Printer' ,N'PRINTER PHOTO'),
(N'Printer' ,N'SCANNER' ,N'Printer' ,N'SCANNER'),
(N'Printer' ,N'SPECIAL INK' ,N'Printer' ,N'SPECIAL INK'),
(N'Printer' ,N'STICKER CUTTING MACHINE' ,N'Printer' ,N'STICKER CUTTING MACHINE'),
(N'Printer' ,N'STICKER CUTTING MACHINE ACC' ,N'Printer' ,N'STICKER CUTTING MACHINE ACC'),
(N'Printer' ,N'THERMAL' ,N'Printer' ,N'THERMAL'),
(N'Product by Order' ,N'BY ORDER' ,N'Product by Order' ,N'BY ORDER'),
(N'Product by Order' ,N'USMILE' ,N'Product by Order' ,N'USMILE'),
(N'Project and Other' ,N'PROJECTOR' ,N'Project and Other' ,N'PROJECTOR'),
(N'Project Sale' ,N'PROJECT' ,N'Project Sale' ,N'PROJECT'),
(N'Projector' ,N'NULL' ,N'Projector' ,N'NULL'),
(N'Projector' ,N'DLP' ,N'Projector' ,N'DLP'),
(N'Projector' ,N'ETC' ,N'Projector' ,N'ETC'),
(N'Projector' ,N'LASER' ,N'Projector' ,N'LASER'),
(N'Projector' ,N'LCD' ,N'Projector' ,N'LCD'),
(N'Projector' ,N'PROJECTOR' ,N'Projector' ,N'PROJECTOR'),
(N'Projector' ,N'PROJECTOR ACCESSORIES' ,N'Projector' ,N'PROJECTOR ACCESSORIES'),
(N'Projector' ,N'PROJECTOR SCREENS' ,N'Projector' ,N'PROJECTOR SCREENS'),
(N'Projector' ,N'X' ,N'Projector' ,N'X'),
(N'Promo Operator' ,N'0' ,N'Promo Operator' ,N'0'),
(N'Promo Operator' ,N'0-299' ,N'Promo Operator' ,N'0-299'),
(N'Promo Operator' ,N'1099' ,N'Promo Operator' ,N'1099'),
(N'Promo Operator' ,N'1149' ,N'Promo Operator' ,N'1149'),
(N'Promo Operator' ,N'1199' ,N'Promo Operator' ,N'1199'),
(N'Promo Operator' ,N'1200-UP' ,N'Promo Operator' ,N'1200-UP'),
(N'Promo Operator' ,N'1299' ,N'Promo Operator' ,N'1299'),
(N'Promo Operator' ,N'1349' ,N'Promo Operator' ,N'1349'),
(N'Promo Operator' ,N'1399' ,N'Promo Operator' ,N'1399'),
(N'Promo Operator' ,N'1499' ,N'Promo Operator' ,N'1499'),
(N'Promo Operator' ,N'150' ,N'Promo Operator' ,N'150'),
(N'Promo Operator' ,N'1599' ,N'Promo Operator' ,N'1599'),
(N'Promo Operator' ,N'1699' ,N'Promo Operator' ,N'1699'),
(N'Promo Operator' ,N'1899' ,N'Promo Operator' ,N'1899'),
(N'Promo Operator' ,N'199' ,N'Promo Operator' ,N'199'),
(N'Promo Operator' ,N'1999' ,N'Promo Operator' ,N'1999'),
(N'Promo Operator' ,N'2199' ,N'Promo Operator' ,N'2199'),
(N'Promo Operator' ,N'233' ,N'Promo Operator' ,N'233'),
(N'Promo Operator' ,N'2599' ,N'Promo Operator' ,N'2599'),
(N'Promo Operator' ,N'299' ,N'Promo Operator' ,N'299'),
(N'Promo Operator' ,N'2999' ,N'Promo Operator' ,N'2999'),
(N'Promo Operator' ,N'300-599' ,N'Promo Operator' ,N'300-599'),
(N'Promo Operator' ,N'333' ,N'Promo Operator' ,N'333'),
(N'Promo Operator' ,N'349' ,N'Promo Operator' ,N'349'),
(N'Promo Operator' ,N'350' ,N'Promo Operator' ,N'350'),
(N'Promo Operator' ,N'399' ,N'Promo Operator' ,N'399'),
(N'Promo Operator' ,N'3999' ,N'Promo Operator' ,N'3999'),
(N'Promo Operator' ,N'444' ,N'Promo Operator' ,N'444'),
(N'Promo Operator' ,N'449' ,N'Promo Operator' ,N'449'),
(N'Promo Operator' ,N'450' ,N'Promo Operator' ,N'450'),
(N'Promo Operator' ,N'499' ,N'Promo Operator' ,N'499'),
(N'Promo Operator' ,N'535' ,N'Promo Operator' ,N'535'),
(N'Promo Operator' ,N'549' ,N'Promo Operator' ,N'549'),
(N'Promo Operator' ,N'550' ,N'Promo Operator' ,N'550'),
(N'Promo Operator' ,N'555' ,N'Promo Operator' ,N'555'),
(N'Promo Operator' ,N'569' ,N'Promo Operator' ,N'569'),
(N'Promo Operator' ,N'599' ,N'Promo Operator' ,N'599'),
(N'Promo Operator' ,N'600-899' ,N'Promo Operator' ,N'600-899'),
(N'Promo Operator' ,N'649' ,N'Promo Operator' ,N'649'),
(N'Promo Operator' ,N'669' ,N'Promo Operator' ,N'669'),
(N'Promo Operator' ,N'699' ,N'Promo Operator' ,N'699'),
(N'Promo Operator' ,N'749' ,N'Promo Operator' ,N'749'),
(N'Promo Operator' ,N'799' ,N'Promo Operator' ,N'799'),
(N'Promo Operator' ,N'7999' ,N'Promo Operator' ,N'7999'),
(N'Promo Operator' ,N'849' ,N'Promo Operator' ,N'849'),
(N'Promo Operator' ,N'899' ,N'Promo Operator' ,N'899'),
(N'Promo Operator' ,N'900-1199' ,N'Promo Operator' ,N'900-1199'),
(N'Promo Operator' ,N'949' ,N'Promo Operator' ,N'949'),
(N'Promo Operator' ,N'963' ,N'Promo Operator' ,N'963'),
(N'Promo Operator' ,N'99' ,N'Promo Operator' ,N'99'),
(N'Promo Operator' ,N'999' ,N'Promo Operator' ,N'999'),
(N'Promo Operator' ,N'9999' ,N'Promo Operator' ,N'9999'),
(N'Promo Operator' ,N'CAMPAIGN SIM' ,N'Promo Operator' ,N'CAMPAIGN SIM'),
(N'Promo Operator' ,N'CASH BACK' ,N'Promo Operator' ,N'CASH BACK'),
(N'Promo Operator' ,N'MEMBER SIM' ,N'Promo Operator' ,N'MEMBER SIM'),
(N'Promo Operator' ,N'PREORDER SIM' ,N'Promo Operator' ,N'PREORDER SIM'),
(N'Promo Operator' ,N'PROMOTIONSET SIM' ,N'Promo Operator' ,N'PROMOTIONSET SIM'),
(N'Promo Operator' ,N'TRAD IN' ,N'Promo Operator' ,N'TRAD IN'),
(N'Promo Operator' ,N'TRADEUP' ,N'Promo Operator' ,N'TRADEUP'),
(N'Promo Operator' ,N'TRADEUP SIM' ,N'Promo Operator' ,N'TRADEUP SIM'),
(N'Promo Operator' ,N'ผ่อน0%' ,N'Promo Operator' ,N'ผ่อน0%'),
(N'Ram for Notebook' ,N'RAM FOR NOTEBOOK' ,N'Notebook RAM' ,N'Notebook RAM'),
(N'Ram for PC' ,N'NULL' ,N'PC RAM' ,N'NULL'),
(N'Ram for PC' ,N'ETC' ,N'PC RAM' ,N'ETC'),
(N'Ram for PC' ,N'RAM FOR PC' ,N'PC RAM' ,N'RAM FOR PC'),
(N'Ram for PC' ,N'RAM NB' ,N'PC RAM' ,N'RAM NB'),
(N'Ram for PC' ,N'RAM PC' ,N'PC RAM' ,N'RAM PC'),
(N'Realme Aiot' ,N'REALME ACC' ,N'Realme Aiot' ,N'REALME ACC'),
(N'Realme Aiot' ,N'REALME AUDIO' ,N'Realme Aiot' ,N'REALME AUDIO'),
(N'Realme Aiot' ,N'REALME HOME AUTOMATION' ,N'Realme Aiot' ,N'REALME HOME AUTOMATION'),
(N'Realme Aiot' ,N'REALME PERSONAL HEALTH' ,N'Realme Aiot' ,N'REALME PERSONAL HEALTH'),
(N'Realme Aiot' ,N'REALME POWER BANK' ,N'Realme Aiot' ,N'REALME POWER BANK'),
(N'Realme Aiot' ,N'REALME TRAVEL' ,N'Realme Aiot' ,N'REALME TRAVEL'),
(N'Realme Aiot' ,N'REALME TV' ,N'Realme Aiot' ,N'REALME TV'),
(N'Realme Aiot' ,N'REALME WATCH' ,N'Realme Aiot' ,N'REALME WATCH'),
(N'Rent Apple Watch' ,N'RENT APPLE WATCH' ,N'Rent Apple Watch' ,N'RENT APPLE WATCH'),
(N'Rent BTB' ,N'RENT BTB' ,N'Rent BTB' ,N'RENT BTB'),
(N'Rent BTB (Apple)' ,N'RENT BTB (APPLE)' ,N'Rent BTB (Apple)' ,N'RENT BTB (APPLE)'),
(N'Rent Desktop' ,N'RENT DESKTOP' ,N'Rent Desktop' ,N'RENT DESKTOP'),
(N'Rent DIY' ,N'RENT DIY' ,N'Rent DIY' ,N'RENT DIY'),
(N'Rent iPad' ,N'RENT IPAD' ,N'Rent iPad' ,N'RENT IPAD'),
(N'Rent iPhone' ,N'RENT IPHONE' ,N'Rent iPhone' ,N'RENT IPHONE'),
(N'Rent Mac' ,N'RENT MAC' ,N'Rent Mac' ,N'RENT MAC'),
(N'Rent Notebook' ,N'RENT NOTEBOOK' ,N'Notebook' ,N'Standard Notebook'),
(N'Rent Others' ,N'RENT OTHERS' ,N'Rent Others' ,N'RENT OTHERS'),
(N'Rent Smartphone' ,N'RENT SMARTPHONE' ,N'Rent Smartphone' ,N'RENT SMARTPHONE'),
(N'Rent Smartphone Acc' ,N'RENT SMARTPHONE ACC' ,N'Rent Smartphone Acc' ,N'RENT SMARTPHONE ACC'),
(N'Rent Software' ,N'RENT SOFTWARE' ,N'Rent Software' ,N'RENT SOFTWARE'),
(N'Reserve' ,N'NULL' ,N'Reserve' ,N'NULL'),
(N'Reserve' ,N'-' ,N'Reserve' ,N'-'),
(N'Reserve' ,N'ADAPTER' ,N'Reserve' ,N'ADAPTER'),
(N'Reserve' ,N'BUS-133' ,N'Reserve' ,N'BUS-133'),
(N'Reserve' ,N'DESKTOP' ,N'Reserve' ,N'DESKTOP'),
(N'Reserve' ,N'ETC' ,N'Reserve' ,N'ETC'),
(N'Reserve' ,N'INTEL' ,N'Reserve' ,N'INTEL'),
(N'Reserve' ,N'KEYBOARD' ,N'Reserve' ,N'KEYBOARD'),
(N'Reserve' ,N'LCD TV' ,N'Reserve' ,N'LCD TV'),
(N'Reserve' ,N'NETWORK' ,N'Reserve' ,N'NETWORK'),
(N'Reserve' ,N'RAM PC' ,N'Reserve' ,N'RAM PC'),
(N'Reserve' ,N'RESERVE' ,N'Reserve' ,N'RESERVE'),
(N'Reserve' ,N'SECURITY' ,N'Reserve' ,N'SECURITY'),
(N'Reserve' ,N'SERVER' ,N'Reserve' ,N'SERVER'),
(N'Reserve' ,N'THERMAL' ,N'Reserve' ,N'THERMAL'),
(N'Reserve' ,N'X' ,N'Reserve' ,N'X'),
(N'Reserve' ,N'XX' ,N'Reserve' ,N'XX'),
(N'Seasonal' ,N'MISCELLANEOUS' ,N'Seasonal' ,N'MISCELLANEOUS'),
(N'Seasonal' ,N'REDEEM' ,N'Seasonal' ,N'REDEEM'),
(N'Seasonal' ,N'SEASONAL ACCESSORIES' ,N'Seasonal' ,N'SEASONAL ACCESSORIES'),
(N'Security' ,N'ACCESSORY  CCTV' ,N'Security' ,N'ACCESSORY  CCTV'),
(N'Security' ,N'ADAPTOR' ,N'Security' ,N'ADAPTOR'),
(N'Security' ,N'BRACKET' ,N'Security' ,N'BRACKET'),
(N'Security' ,N'CABLE' ,N'Security' ,N'CABLE'),
(N'Security' ,N'CAMERA 420 TVL' ,N'Security' ,N'CAMERA 420 TVL'),
(N'Security' ,N'CAMERA 520 TVL' ,N'Security' ,N'CAMERA 520 TVL'),
(N'Security' ,N'CAMERA 600 TVL' ,N'Security' ,N'CAMERA 600 TVL'),
(N'Security' ,N'CAMERA 700 TVL' ,N'Security' ,N'CAMERA 700 TVL'),
(N'Security' ,N'CCTV' ,N'Security' ,N'CCTV'),
(N'Security' ,N'CCTV CAMERA' ,N'Security' ,N'CCTV CAMERA'),
(N'Security' ,N'CONTROL BOX' ,N'Security' ,N'CONTROL BOX'),
(N'Security' ,N'DIY HOME SECURITY' ,N'Security' ,N'DIY HOME SECURITY'),
(N'Security' ,N'DVR' ,N'Security' ,N'DVR'),
(N'Security' ,N'DVR KIT' ,N'Security' ,N'DVR KIT'),
(N'Security' ,N'HI-TECH SECURITY' ,N'Security' ,N'HI-TECH SECURITY'),
(N'Security' ,N'HOME SECURITY' ,N'Security' ,N'HOME SECURITY'),
(N'Security' ,N'HOUSING' ,N'Security' ,N'HOUSING'),
(N'Security' ,N'LENS' ,N'Security' ,N'LENS'),
(N'Security' ,N'POWERSUPPLY CCTV' ,N'Security' ,N'POWERSUPPLY CCTV'),
(N'Security' ,N'SECURITY ACCESSORIES' ,N'Security' ,N'SECURITY ACCESSORIES'),
(N'Security' ,N'WI-FI CAMERA' ,N'Security' ,N'WI-FI CAMERA'),
(N'Selling Expense' ,N'ถุงใส่สินค้า' ,N'Selling Expense' ,N'ถุงใส่สินค้า'),
(N'Selling Expense' ,N'เทปหิ้วสินค้า' ,N'Selling Expense' ,N'เทปหิ้วสินค้า'),
(N'Service' ,N'AE' ,N'Service' ,N'AE'),
(N'Service' ,N'CLOUD SERVICES' ,N'Service' ,N'CLOUD SERVICES'),
(N'Service' ,N'ICARE' ,N'Service' ,N'ICARE'),
(N'Service' ,N'ISTUDIO SERVICE' ,N'Service' ,N'ISTUDIO SERVICE'),
(N'Service' ,N'SERVICE' ,N'Service' ,N'SERVICE'),
(N'Sim Card' ,N'SIM DEMO' ,N'Sim Card' ,N'SIM DEMO'),
(N'Sim Card' ,N'SIM EXTRA AVD PAYMENT' ,N'Sim Card' ,N'SIM EXTRA AVD PAYMENT'),
(N'Sim Card' ,N'SIM แบบเติมเงิน' ,N'Sim Card' ,N'SIM แบบเติมเงิน'),
(N'Sim Card' ,N'SIM แบบรายเดือน' ,N'Sim Card' ,N'SIM แบบรายเดือน'),
(N'Small Appliance' ,N'ACCESSORIES' ,N'Small Appliance' ,N'ACCESSORIES'),
(N'Small Appliance' ,N'AIR FRYER' ,N'Small Appliance' ,N'AIR FRYER'),
(N'Small Appliance' ,N'AIR FRYER PREMIUM' ,N'Small Appliance' ,N'AIR FRYER PREMIUM'),
(N'Small Appliance' ,N'AIR PURIFIER' ,N'Small Appliance' ,N'AIR PURIFIER'),
(N'Small Appliance' ,N'AIR PURIFIER ACCESSROY' ,N'Small Appliance' ,N'AIR PURIFIER ACCESSROY'),
(N'Small Appliance' ,N'AIR PURIFIER AIOT' ,N'Small Appliance' ,N'AIR PURIFIER AIOT'),
(N'Small Appliance' ,N'AIR PURIFIER CAR' ,N'Small Appliance' ,N'AIR PURIFIER CAR'),
(N'Small Appliance' ,N'BLENDER' ,N'Small Appliance' ,N'BLENDER'),
(N'Small Appliance' ,N'CITRUS JUICER' ,N'Small Appliance' ,N'CITRUS JUICER'),
(N'Small Appliance' ,N'CLEAN STATION' ,N'Small Appliance' ,N'CLEAN STATION'),
(N'Small Appliance' ,N'COFFEE MAKER' ,N'Small Appliance' ,N'COFFEE MAKER'),
(N'Small Appliance' ,N'COFFEE MAKER CAPSULES' ,N'Small Appliance' ,N'COFFEE MAKER CAPSULES'),
(N'Small Appliance' ,N'COOKING PAN & STOVE' ,N'Small Appliance' ,N'COOKING PAN & STOVE'),
(N'Small Appliance' ,N'COOKING PAN & STOVE 1 GAS' ,N'Small Appliance' ,N'COOKING PAN & STOVE 1 GAS'),
(N'Small Appliance' ,N'COOKING PAN & STOVE 2 GAS' ,N'Small Appliance' ,N'COOKING PAN & STOVE 2 GAS'),
(N'Small Appliance' ,N'COOKING PAN & STOVE INDUCTION' ,N'Small Appliance' ,N'COOKING PAN & STOVE INDUCTION'),
(N'Small Appliance' ,N'COOKING PAN & STOVE INDUCTION PREMIUM' ,N'Small Appliance' ,N'COOKING PAN & STOVE INDUCTION PREMIUM'),
(N'Small Appliance' ,N'DRY IRON' ,N'Small Appliance' ,N'DRY IRON'),
(N'Small Appliance' ,N'FAN' ,N'Small Appliance' ,N'FAN'),
(N'Small Appliance' ,N'FAN ACCESSORY' ,N'Small Appliance' ,N'FAN ACCESSORY'),
(N'Small Appliance' ,N'FAN AIR COOLING' ,N'Small Appliance' ,N'FAN AIR COOLING'),
(N'Small Appliance' ,N'FAN INDUSTRIAL' ,N'Small Appliance' ,N'FAN INDUSTRIAL'),
(N'Small Appliance' ,N'FAN ORBIT' ,N'Small Appliance' ,N'FAN ORBIT'),
(N'Small Appliance' ,N'FAN SLIDE' ,N'Small Appliance' ,N'FAN SLIDE'),
(N'Small Appliance' ,N'FAN STAND' ,N'Small Appliance' ,N'FAN STAND'),
(N'Small Appliance' ,N'FAN TABLE' ,N'Small Appliance' ,N'FAN TABLE'),
(N'Small Appliance' ,N'FAN TOWER' ,N'Small Appliance' ,N'FAN TOWER'),
(N'Small Appliance' ,N'FAN VENTILILION' ,N'Small Appliance' ,N'FAN VENTILILION'),
(N'Small Appliance' ,N'FAN WALL MOUNT' ,N'Small Appliance' ,N'FAN WALL MOUNT'),
(N'Small Appliance' ,N'FOOD PROCESSOR BLENDER' ,N'Small Appliance' ,N'FOOD PROCESSOR BLENDER'),
(N'Small Appliance' ,N'FOOD PROCESSOR BLENDER PREMIUM' ,N'Small Appliance' ,N'FOOD PROCESSOR BLENDER PREMIUM'),
(N'Small Appliance' ,N'FOOD PROCESSOR JULCE' ,N'Small Appliance' ,N'FOOD PROCESSOR JULCE'),
(N'Small Appliance' ,N'FOOD PROCESSOR MIXER' ,N'Small Appliance' ,N'FOOD PROCESSOR MIXER'),
(N'Small Appliance' ,N'GRILL PLATES' ,N'Small Appliance' ,N'GRILL PLATES'),
(N'Small Appliance' ,N'HAIRDRYER' ,N'Small Appliance' ,N'HAIRDRYER'),
(N'Small Appliance' ,N'ICE MAKER' ,N'Small Appliance' ,N'ICE MAKER'),
(N'Small Appliance' ,N'IRON' ,N'Small Appliance' ,N'IRON'),
(N'Small Appliance' ,N'IRON DRY' ,N'Small Appliance' ,N'IRON DRY'),
(N'Small Appliance' ,N'IRON GARMENT STEAMER' ,N'Small Appliance' ,N'IRON GARMENT STEAMER'),
(N'Small Appliance' ,N'IRON PREMIUM' ,N'Small Appliance' ,N'IRON PREMIUM'),
(N'Small Appliance' ,N'IRON STEAM' ,N'Small Appliance' ,N'IRON STEAM'),
(N'Small Appliance' ,N'IRON STEAM GENERATOR' ,N'Small Appliance' ,N'IRON STEAM GENERATOR'),
(N'Small Appliance' ,N'IRON STEAM STATION' ,N'Small Appliance' ,N'IRON STEAM STATION'),
(N'Small Appliance' ,N'KETTLE' ,N'Small Appliance' ,N'KETTLE'),
(N'Small Appliance' ,N'MICROWAVE' ,N'Small Appliance' ,N'MICROWAVE'),
(N'Small Appliance' ,N'MICROWAVE OVEN' ,N'Small Appliance' ,N'MICROWAVE OVEN'),
(N'Small Appliance' ,N'MICROWAVE PREMIUM' ,N'Small Appliance' ,N'MICROWAVE PREMIUM'),
(N'Small Appliance' ,N'MOSQUITO TRAP' ,N'Small Appliance' ,N'MOSQUITO TRAP'),
(N'Small Appliance' ,N'MULTI COOKER' ,N'Small Appliance' ,N'MULTI COOKER'),
(N'Small Appliance' ,N'OVEN' ,N'Small Appliance' ,N'OVEN'),
(N'Small Appliance' ,N'OVEN POT' ,N'Small Appliance' ,N'OVEN POT'),
(N'Small Appliance' ,N'RICE COOKER' ,N'Small Appliance' ,N'RICE COOKER'),
(N'Small Appliance' ,N'RICE COOKER DIGITAL' ,N'Small Appliance' ,N'RICE COOKER DIGITAL'),
(N'Small Appliance' ,N'RICE COOKER PREMIUM' ,N'Small Appliance' ,N'RICE COOKER PREMIUM'),
(N'Small Appliance' ,N'SMALL APPLIANCE PREMIUM' ,N'Small Appliance' ,N'SMALL APPLIANCE PREMIUM'),
(N'Small Appliance' ,N'STAND MIXER' ,N'Small Appliance' ,N'STAND MIXER'),
(N'Small Appliance' ,N'VACUUM CLEANER CANISTER' ,N'Small Appliance' ,N'VACUUM CLEANER CANISTER'),
(N'Small Appliance' ,N'VACUUM CLEANER PREMIUM' ,N'Small Appliance' ,N'VACUUM CLEANER PREMIUM'),
(N'Small Appliance' ,N'VACUUM CLEANER ROBOT' ,N'Small Appliance' ,N'VACUUM CLEANER ROBOT'),
(N'Small Appliance' ,N'VACUUM CLEANER STICK' ,N'Small Appliance' ,N'VACUUM CLEANER STICK'),
(N'Small Appliance Demo' ,N'AIR FRYER DEMO' ,N'Small Appliance Demo' ,N'AIR FRYER DEMO'),
(N'Small Appliance Demo' ,N'AIR PURIFIER DEMO' ,N'Small Appliance Demo' ,N'AIR PURIFIER DEMO'),
(N'Small Appliance Demo' ,N'FAN AIR COOLING' ,N'Small Appliance Demo' ,N'FAN AIR COOLING'),
(N'Small Appliance Demo' ,N'FAN STAND DEMO' ,N'Small Appliance Demo' ,N'FAN STAND DEMO'),
(N'Small Appliance Demo' ,N'MICROWAVE DEMO' ,N'Small Appliance Demo' ,N'MICROWAVE DEMO'),
(N'Small Appliance Demo' ,N'MICROWAVE OVEN DEMO' ,N'Small Appliance Demo' ,N'MICROWAVE OVEN DEMO'),
(N'Small Appliance Demo' ,N'SMALL APPLIANCE DEMO' ,N'Small Appliance Demo' ,N'SMALL APPLIANCE DEMO'),
(N'Small Appliance Demo' ,N'VACUUM DEMO' ,N'Small Appliance Demo' ,N'VACUUM DEMO'),
(N'Smart Living' ,N'AMAZON ECHO' ,N'Smart Living' ,N'AMAZON ECHO'),
(N'Smart Living' ,N'APPLE HOMEKIT' ,N'Smart Living' ,N'APPLE HOMEKIT'),
(N'Smart Living' ,N'EV CHARGER' ,N'Smart Living' ,N'EV CHARGER'),
(N'Smart Living' ,N'GARDEN' ,N'Smart Living' ,N'GARDEN'),
(N'Smart Living' ,N'GOOGLE HOME' ,N'Smart Living' ,N'GOOGLE HOME'),
(N'Smart Living' ,N'HOME ENTERTAINMENT' ,N'Smart Living' ,N'HOME ENTERTAINMENT'),
(N'Smart Living' ,N'HOME ENTERTAINMENT PRODUCTS' ,N'Smart Living' ,N'HOME ENTERTAINMENT PRODUCTS'),
(N'Smart Living' ,N'SMART GLASSES' ,N'Smart Living' ,N'SMART GLASSES'),
(N'Smart Living' ,N'SMART LIVING PRODUCTS' ,N'Smart Living' ,N'SMART LIVING PRODUCTS'),
(N'Smartphone' ,N'NULL' ,N'Smartphone' ,N'NULL'),
(N'Smartphone' ,N'ACCESSORY DIGITAL CAMERA' ,N'Smartphone' ,N'ACCESSORY DIGITAL CAMERA'),
(N'Smartphone' ,N'ACCESSORY SMARTPHONE' ,N'Smartphone' ,N'ACCESSORY SMARTPHONE'),
(N'Smartphone' ,N'ACER SMARTPHONE' ,N'Smartphone' ,N'ACER SMARTPHONE'),
(N'Smartphone' ,N'AIS SMARTPHONE' ,N'Smartphone' ,N'AIS SMARTPHONE'),
(N'Smartphone' ,N'ALCATEL SMARTPHONE' ,N'Smartphone' ,N'ALCATEL SMARTPHONE'),
(N'Smartphone' ,N'ASUS SMARTPHONE' ,N'Smartphone' ,N'ASUS SMARTPHONE'),
(N'Smartphone' ,N'BENCO SMARTPHONE' ,N'Smartphone' ,N'BENCO SMARTPHONE'),
(N'Smartphone' ,N'CHERRY SMARTPHONE' ,N'Smartphone' ,N'CHERRY SMARTPHONE'),
(N'Smartphone' ,N'CMF SMARTPHONE' ,N'Smartphone' ,N'CMF SMARTPHONE'),
(N'Smartphone' ,N'DTAC SMARTPHONE' ,N'Smartphone' ,N'DTAC SMARTPHONE'),
(N'Smartphone' ,N'ETC' ,N'Smartphone' ,N'ETC'),
(N'Smartphone' ,N'GIONEE SMARTPHONE' ,N'Smartphone' ,N'GIONEE SMARTPHONE'),
(N'Smartphone' ,N'GPS' ,N'Smartphone' ,N'GPS'),
(N'Smartphone' ,N'HONOR SMARTPHONE' ,N'Smartphone' ,N'HONOR SMARTPHONE'),
(N'Smartphone' ,N'HUAWEI SMARTPHONE' ,N'Smartphone' ,N'HUAWEI SMARTPHONE'),
(N'Smartphone' ,N'IBIZ SMARTPHONE' ,N'Smartphone' ,N'IBIZ SMARTPHONE'),
(N'Smartphone' ,N'IMOBILE SMARTPHONE' ,N'Smartphone' ,N'IMOBILE SMARTPHONE'),
(N'Smartphone' ,N'INFINIX SMARTPHONE' ,N'Smartphone' ,N'INFINIX SMARTPHONE'),
(N'Smartphone' ,N'IQOO SMARTPHONE' ,N'Smartphone' ,N'IQOO SMARTPHONE'),
(N'Smartphone' ,N'LENOVO SMARTPHONE' ,N'Smartphone' ,N'LENOVO SMARTPHONE'),
(N'Smartphone' ,N'MICROSOFT SMARTPHONE' ,N'Smartphone' ,N'MICROSOFT SMARTPHONE'),
(N'Smartphone' ,N'MOTOROLA SMARTPHONE' ,N'Smartphone' ,N'MOTOROLA SMARTPHONE'),
(N'Smartphone' ,N'NOKIA SMARTPHONE' ,N'Smartphone' ,N'NOKIA SMARTPHONE'),
(N'Smartphone' ,N'NOTHING SMARTPHONE' ,N'Smartphone' ,N'NOTHING SMARTPHONE'),
(N'Smartphone' ,N'ONEPLUS SMARTPHONE' ,N'Smartphone' ,N'ONEPLUS SMARTPHONE'),
(N'Smartphone' ,N'OPPO SMARTPHONE' ,N'Smartphone' ,N'OPPO SMARTPHONE'),
(N'Smartphone' ,N'PDA ACCESSORY' ,N'Smartphone' ,N'PDA ACCESSORY'),
(N'Smartphone' ,N'PDA PHONE' ,N'Smartphone' ,N'PDA PHONE'),
(N'Smartphone' ,N'PREMIUM DIGITAL CAMERA' ,N'Smartphone' ,N'PREMIUM DIGITAL CAMERA'),
(N'Smartphone' ,N'PREMIUM SMARTPHONE' ,N'Smartphone' ,N'PREMIUM SMARTPHONE'),
(N'Smartphone' ,N'PROMOTION' ,N'Smartphone' ,N'PROMOTION'),
(N'Smartphone' ,N'REALME SMARTPHONE' ,N'Smartphone' ,N'REALME SMARTPHONE'),
(N'Smartphone' ,N'SAMSUNG SMARTPHONE' ,N'Smartphone' ,N'SAMSUNG SMARTPHONE'),
(N'Smartphone' ,N'SMARTPHONE' ,N'Smartphone' ,N'SMARTPHONE'),
(N'Smartphone' ,N'SMARTPHONE PROMO CODE' ,N'Smartphone' ,N'SMARTPHONE PROMO CODE'),
(N'Smartphone' ,N'SMARTPHONE-DEMO' ,N'Smartphone' ,N'SMARTPHONE-DEMO'),
(N'Smartphone' ,N'SONY SMARTPHONE' ,N'Smartphone' ,N'SONY SMARTPHONE'),
(N'Smartphone' ,N'SUMSUNG SMARTPHONE' ,N'Smartphone' ,N'SUMSUNG SMARTPHONE'),
(N'Smartphone' ,N'TALKING DICT' ,N'Smartphone' ,N'TALKING DICT'),
(N'Smartphone' ,N'TCL SMARTPHONE' ,N'Smartphone' ,N'TCL SMARTPHONE'),
(N'Smartphone' ,N'TECNO SMARTPHONE' ,N'Smartphone' ,N'TECNO SMARTPHONE'),
(N'Smartphone' ,N'TRUEMOVE SMARTPHONE' ,N'Smartphone' ,N'TRUEMOVE SMARTPHONE'),
(N'Smartphone' ,N'VIVO SMARTPHONE' ,N'Smartphone' ,N'VIVO SMARTPHONE'),
(N'Smartphone' ,N'WIKO SMARTPHONE' ,N'Smartphone' ,N'WIKO SMARTPHONE'),
(N'Smartphone' ,N'XIAOMI SMARTPHONE' ,N'Smartphone' ,N'XIAOMI SMARTPHONE'),
(N'Smartphone' ,N'ZTE SMARTPHONE' ,N'Smartphone' ,N'ZTE SMARTPHONE'),
(N'Smartphone Acc' ,N'ACCESSORIES' ,N'Smartphone Acc' ,N'ACCESSORIES'),
(N'Smartphone Acc' ,N'BATTERY' ,N'Smartphone Acc' ,N'BATTERY'),
(N'Smartphone Acc' ,N'BOONCHAI' ,N'Smartphone Acc' ,N'BOONCHAI'),
(N'Smartphone Acc' ,N'CABLE' ,N'Smartphone Acc' ,N'CABLE'),
(N'Smartphone Acc' ,N'COVERCASE' ,N'Smartphone Acc' ,N'COVERCASE'),
(N'Smartphone Acc' ,N'GEAR' ,N'Smartphone Acc' ,N'GEAR'),
(N'Smartphone Acc' ,N'HEADSET' ,N'Smartphone Acc' ,N'HEADSET'),
(N'Smartphone Acc' ,N'POWER' ,N'Smartphone Acc' ,N'POWER'),
(N'Smartphone Acc' ,N'REALME ACCESSORY' ,N'Smartphone Acc' ,N'REALME ACCESSORY'),
(N'Smartphone Acc' ,N'SMARTPHONE ACCESSORY' ,N'Smartphone Acc' ,N'SMARTPHONE ACCESSORY'),
(N'Smartphone Acc' ,N'SMARTWATCH' ,N'Smartphone Acc' ,N'SMARTWATCH'),
(N'Smartphone Acc' ,N'WATCH' ,N'Smartphone Acc' ,N'WATCH'),
(N'Smartphone Acc Demo' ,N'SMARTPHONE ACC DEMO' ,N'Smartphone Acc Demo' ,N'SMARTPHONE ACC DEMO'),
(N'Smartphone AIS' ,N'AIS SMARTPHONE' ,N'Smartphone AIS' ,N'AIS SMARTPHONE'),
(N'Smartphone AIS' ,N'APPLE IPHONE' ,N'Smartphone AIS' ,N'APPLE IPHONE'),
(N'Smartphone AIS' ,N'OPPO SMARTPHONE' ,N'Smartphone AIS' ,N'OPPO SMARTPHONE'),
(N'Smartphone AIS' ,N'PROMOTION' ,N'Smartphone AIS' ,N'PROMOTION'),
(N'Smartphone AIS' ,N'SAMSUNG SMARTPHONE' ,N'Smartphone AIS' ,N'SAMSUNG SMARTPHONE'),
(N'Smartphone AIS' ,N'SONY SMARTPHONE' ,N'Smartphone AIS' ,N'SONY SMARTPHONE'),
(N'Smartphone AIS' ,N'ZTE SMARTPHONE' ,N'Smartphone AIS' ,N'ZTE SMARTPHONE'),
(N'Smartphone Demo' ,N'HONOR SMARTPHONE' ,N'Smartphone Demo' ,N'HONOR SMARTPHONE'),
(N'Smartphone Demo' ,N'IQOO SMARTPHONE' ,N'Smartphone Demo' ,N'IQOO SMARTPHONE'),
(N'Smartphone Demo' ,N'REALME DEMO' ,N'Smartphone Demo' ,N'REALME DEMO'),
(N'Smartphone Demo' ,N'SMART WATCH' ,N'Smartphone Demo' ,N'SMART WATCH'),
(N'Smartphone Demo' ,N'SMARTPHONE ACC DEMO' ,N'Smartphone Demo' ,N'SMARTPHONE ACC DEMO'),
(N'Smartphone Demo' ,N'SMARTPHONE DEMO' ,N'Smartphone Demo' ,N'SMARTPHONE DEMO'),
(N'Smartwatch' ,N'ACTIVITY MONITOR' ,N'Smartwatch' ,N'ACTIVITY MONITOR'),
(N'Smartwatch' ,N'ACTIVITY TRACKER' ,N'Smartwatch' ,N'ACTIVITY TRACKER'),
(N'Smartwatch' ,N'GADGET' ,N'Smartwatch' ,N'GADGET'),
(N'Smartwatch' ,N'KIDS WATCH' ,N'Smartwatch' ,N'KIDS WATCH'),
(N'Smartwatch' ,N'LIFESTYLE' ,N'Smartwatch' ,N'LIFESTYLE'),
(N'Smartwatch' ,N'SMART BAND' ,N'Smartwatch' ,N'SMART BAND'),
(N'Smartwatch' ,N'SMART WATCH' ,N'Smartwatch' ,N'SMART WATCH'),
(N'Smartwatch' ,N'SMARTWATCH ACCESSORIES' ,N'Smartwatch' ,N'SMARTWATCH ACCESSORIES'),
(N'Smartwatch' ,N'WATCH' ,N'Smartwatch' ,N'WATCH'),
(N'Smile' ,N'GEFORCENOW' ,N'Smile' ,N'GEFORCENOW'),
(N'Smile' ,N'INSURANCE' ,N'Smile' ,N'INSURANCE'),
(N'Smile' ,N'SCREEN CARE' ,N'Smile' ,N'SCREEN CARE'),
(N'Smile' ,N'SERVICE' ,N'Smile' ,N'SERVICE'),
(N'Smile' ,N'SMILE SERVICE' ,N'Smile' ,N'SMILE SERVICE'),
(N'Software' ,N'NULL' ,N'Software' ,N'NULL'),
(N'Software' ,N'-' ,N'Software' ,N'-'),
(N'Software' ,N'.' ,N'Software' ,N'.'),
(N'Software' ,N'ANTIVIRUS' ,N'Software' ,N'ANTIVIRUS'),
(N'Software' ,N'ANTIVIRUS & SECURITY' ,N'Software' ,N'ANTIVIRUS & SECURITY'),
(N'Software' ,N'ANTIVIRUS SECURITY' ,N'Software' ,N'ANTIVIRUS SECURITY'),
(N'Software' ,N'APPLICATION FOR BUSINESS' ,N'Software' ,N'APPLICATION FOR BUSINESS'),
(N'Software' ,N'APPLICATION FOR EDUCATIONAL' ,N'Software' ,N'APPLICATION FOR EDUCATIONAL'),
(N'Software' ,N'BUSINESS' ,N'Software' ,N'BUSINESS'),
(N'Software' ,N'CARE PACK' ,N'Software' ,N'CARE PACK'),
(N'Software' ,N'ETC' ,N'Software' ,N'ETC'),
(N'Software' ,N'GAMING' ,N'Software' ,N'GAMING'),
(N'Software' ,N'INTERNET SECURITY' ,N'Software' ,N'INTERNET SECURITY'),
(N'Software' ,N'MICROSOFT ONLINE' ,N'Software' ,N'MICROSOFT ONLINE'),
(N'Software' ,N'OPERATING SYSTEMS' ,N'Software' ,N'OPERATING SYSTEMS'),
(N'Software' ,N'SOFTWARE' ,N'Software' ,N'SOFTWARE'),
(N'Software' ,N'SOFTWARE GAME' ,N'Software' ,N'SOFTWARE GAME'),
(N'Software' ,N'TOTAL SECURITY' ,N'Software' ,N'TOTAL SECURITY'),
(N'Solar Roof Top' ,N'SOLAR ACCESSORIES' ,N'Solar Roof Top' ,N'SOLAR ACCESSORIES'),
(N'Solar Roof Top' ,N'SOLAR CELL BATTERY' ,N'Solar Roof Top' ,N'SOLAR CELL BATTERY'),
(N'Solar Roof Top' ,N'SOLAR OTHERS' ,N'Solar Roof Top' ,N'SOLAR OTHERS'),
(N'Solar Roof Top' ,N'SOLAR PACKAGE SET' ,N'Solar Roof Top' ,N'SOLAR PACKAGE SET'),
(N'Solid State Drive Internal (SSD)' ,N'ACCESSORIES SSD' ,N'Solid State Drive Internal (SSD)' ,N'ACCESSORIES SSD'),
(N'Solid State Drive Internal (SSD)' ,N'SOLID STATE DRIVE INTERNAL (SSD)' ,N'Solid State Drive Internal (SSD)' ,N'SOLID STATE DRIVE INTERNAL (SSD)'),
(N'Speaker' ,N'NULL' ,N'Speaker' ,N'NULL'),
(N'Speaker' ,N'-' ,N'Speaker' ,N'-'),
(N'Speaker' ,N'0-500' ,N'Speaker' ,N'0-500'),
(N'Speaker' ,N'1001-3000' ,N'Speaker' ,N'1001-3000'),
(N'Speaker' ,N'2' ,N'Speaker' ,N'2'),
(N'Speaker' ,N'2.1' ,N'Speaker' ,N'2.1'),
(N'Speaker' ,N'3001-5000' ,N'Speaker' ,N'3001-5000'),
(N'Speaker' ,N'5.1' ,N'Speaker' ,N'5.1'),
(N'Speaker' ,N'5001 UP' ,N'Speaker' ,N'5001 UP'),
(N'Speaker' ,N'501-1000' ,N'Speaker' ,N'501-1000'),
(N'Speaker' ,N'ALL IN ONE' ,N'Speaker' ,N'ALL IN ONE'),
(N'Speaker' ,N'AUDIO ACCESSORY' ,N'Speaker' ,N'AUDIO ACCESSORY'),
(N'Speaker' ,N'BLUETOOTH 2.0' ,N'Speaker' ,N'BLUETOOTH 2.0'),
(N'Speaker' ,N'BLUETOOTH 2.1' ,N'Speaker' ,N'BLUETOOTH 2.1'),
(N'Speaker' ,N'BLUETOOTH SPEAKER' ,N'Speaker' ,N'BLUETOOTH SPEAKER'),
(N'Speaker' ,N'BLUETOOTH SPEAKER 2.0' ,N'Speaker' ,N'BLUETOOTH SPEAKER 2.0'),
(N'Speaker' ,N'BLUETOOTH SPEAKER 2.1' ,N'Speaker' ,N'BLUETOOTH SPEAKER 2.1'),
(N'Speaker' ,N'CPU ACCESSORY' ,N'Speaker' ,N'CPU ACCESSORY'),
(N'Speaker' ,N'DEMO SPEAKER' ,N'Speaker' ,N'DEMO SPEAKER'),
(N'Speaker' ,N'DEMO UNIT' ,N'Speaker' ,N'DEMO UNIT'),
(N'Speaker' ,N'ETC' ,N'Speaker' ,N'ETC'),
(N'Speaker' ,N'FOR PC, NB' ,N'Speaker' ,N'FOR PC, NB'),
(N'Speaker' ,N'HOME SPEAKER' ,N'Speaker' ,N'HOME SPEAKER'),
(N'Speaker' ,N'MADE FOR DEVICE' ,N'Speaker' ,N'MADE FOR DEVICE'),
(N'Speaker' ,N'MUSIC STREAMING' ,N'Speaker' ,N'MUSIC STREAMING'),
(N'Speaker' ,N'PARTY SPEAKER' ,N'Speaker' ,N'PARTY SPEAKER'),
(N'Speaker' ,N'PC SPEAKER' ,N'Speaker' ,N'PC SPEAKER'),
(N'Speaker' ,N'PC SPEAKER 2.0 CHANNEL' ,N'Speaker' ,N'PC SPEAKER 2.0 CHANNEL'),
(N'Speaker' ,N'PC SPEAKER 2.1 CHANNEL' ,N'Speaker' ,N'PC SPEAKER 2.1 CHANNEL'),
(N'Speaker' ,N'PORTABLE SPEAKER' ,N'Speaker' ,N'PORTABLE SPEAKER'),
(N'Speaker' ,N'SPEAKER GRADE B' ,N'Speaker' ,N'SPEAKER GRADE B'),
(N'Speaker' ,N'SPEAKER SOUNDBAR' ,N'Speaker' ,N'SPEAKER SOUNDBAR'),
(N'Speaker' ,N'TURNTABLE' ,N'Speaker' ,N'TURNTABLE'),
(N'Speaker' ,N'VV' ,N'Speaker' ,N'VV'),
(N'Speaker' ,N'X' ,N'Speaker' ,N'X'),
(N'Speaker Demo' ,N'NULL' ,N'Speaker Demo' ,N'NULL'),
(N'Speaker Demo' ,N'CPU DESKTOP' ,N'Speaker Demo' ,N'CPU DESKTOP'),
(N'Speaker Demo' ,N'CPU LAPTOP' ,N'Speaker Demo' ,N'CPU LAPTOP'),
(N'Speaker Demo' ,N'IPAD ACCESSORY' ,N'Speaker Demo' ,N'IPAD ACCESSORY'),
(N'Speaker Demo' ,N'IPOD/IPHONE ACCESSORY' ,N'Speaker Demo' ,N'IPOD/IPHONE ACCESSORY'),
(N'Stationary' ,N'BOOK NOTE' ,N'Stationary' ,N'BOOK NOTE'),
(N'Stationary' ,N'CALCULATOR' ,N'Stationary' ,N'CALCULATOR'),
(N'Stationary' ,N'COLOUR' ,N'Stationary' ,N'COLOUR'),
(N'Stationary' ,N'FILE INDEX' ,N'Stationary' ,N'FILE INDEX'),
(N'Stationary' ,N'OTHER' ,N'Stationary' ,N'OTHER'),
(N'Stationary' ,N'PEN AND RELATED' ,N'Stationary' ,N'PEN AND RELATED'),
(N'Stationary' ,N'SCISSORS AND RELATED' ,N'Stationary' ,N'SCISSORS AND RELATED'),
(N'Stationary' ,N'STAPLER AND RELATED' ,N'Stationary' ,N'STAPLER AND RELATED'),
(N'Streaming' ,N'CAPTURE CARD' ,N'Streaming' ,N'CAPTURE CARD'),
(N'Streaming' ,N'CAST PRODUCT' ,N'Streaming' ,N'CAST PRODUCT'),
(N'Streaming' ,N'GAMING' ,N'Streaming' ,N'GAMING'),
(N'Streaming' ,N'GAMING STREAMING' ,N'Streaming' ,N'GAMING STREAMING'),
(N'Streaming' ,N'MOBILE STREAMING' ,N'Streaming' ,N'MOBILE STREAMING'),
(N'Streaming' ,N'SPEAKERPHONE' ,N'Streaming' ,N'SPEAKERPHONE'),
(N'Streaming' ,N'STREAMING MICROPHONE' ,N'Streaming' ,N'STREAMING MICROPHONE'),
(N'Streaming' ,N'VIDEO CONFERENCE' ,N'Streaming' ,N'VIDEO CONFERENCE'),
(N'Stylus' ,N'PEN AND TOUCH' ,N'Stylus' ,N'PEN AND TOUCH'),
(N'Stylus' ,N'STYLUS PEN' ,N'Stylus' ,N'STYLUS PEN'),
(N'Tablet Accessories' ,N'ACCESSORIES TABLET' ,N'Accessory' ,N'ACCESSORIES TABLET'),
(N'Tablet Accessories' ,N'CABLE TABLET' ,N'Accessory' ,N'CABLE TABLET'),
(N'Tablet Demo' ,N'TABLET DEMO' ,N'Tablet Demo' ,N'TABLET DEMO'),
(N'Tablet PC' ,N'ACER TABLET' ,N'Tablet PC' ,N'ACER TABLET'),
(N'Tablet PC' ,N'ASUS TABLET' ,N'Tablet PC' ,N'ASUS TABLET'),
(N'Tablet PC' ,N'LENOVO TABLET' ,N'Tablet PC' ,N'LENOVO TABLET'),
(N'Tablet PC' ,N'MICROSOFT TABLET PC' ,N'Tablet PC' ,N'MICROSOFT TABLET PC'),
(N'Tablet PC' ,N'MICROSOFT TABLET' ,N'Tablet PC' ,N'MICROSOFT TABLET'),
(N'Tablet PC' ,N'SAMSUNG TABLET' ,N'Tablet PC' ,N'SAMSUNG TABLET'),
(N'Tablet PC' ,N'TABLET' ,N'Tablet PC' ,N'TABLET'),
(N'Tablet PC' ,N'TRUEMOVE TABLET' ,N'Tablet PC' ,N'TRUEMOVE TABLET'),
(N'Tablet PC' ,N'WIFI' ,N'Tablet PC' ,N'WIFI'),
(N'Tablet PC' ,N'WIFI+3G' ,N'Tablet PC' ,N'WIFI+3G'),
(N'Tablet Smartphone' ,N'ACER TABLET' ,N'Tablet Smartphone' ,N'ACER TABLET'),
(N'Tablet Smartphone' ,N'ALLDOCUBE TABLET ANDROID' ,N'Tablet Smartphone' ,N'ALLDOCUBE TABLET ANDROID'),
(N'Tablet Smartphone' ,N'ASUS TABLET' ,N'Tablet Smartphone' ,N'ASUS TABLET'),
(N'Tablet Smartphone' ,N'BLACKBERRY TABLET' ,N'Tablet Smartphone' ,N'BLACKBERRY TABLET'),
(N'Tablet Smartphone' ,N'CHERRY TABLET' ,N'Tablet Smartphone' ,N'CHERRY TABLET'),
(N'Tablet Smartphone' ,N'DELL TABLET' ,N'Tablet Smartphone' ,N'DELL TABLET'),
(N'Tablet Smartphone' ,N'HONOR TABLET ANDROID' ,N'Tablet Smartphone' ,N'HONOR TABLET ANDROID'),
(N'Tablet Smartphone' ,N'HP TABLET' ,N'Tablet Smartphone' ,N'HP TABLET'),
(N'Tablet Smartphone' ,N'HUAWEI TABLET' ,N'Tablet Smartphone' ,N'HUAWEI TABLET'),
(N'Tablet Smartphone' ,N'HUAWEI TABLET ANDROID' ,N'Tablet Smartphone' ,N'HUAWEI TABLET ANDROID'),
(N'Tablet Smartphone' ,N'I-MOBILE TABLET' ,N'Tablet Smartphone' ,N'I-MOBILE TABLET'),
(N'Tablet Smartphone' ,N'INFINIX TABLET ANDROID' ,N'Tablet Smartphone' ,N'INFINIX TABLET ANDROID'),
(N'Tablet Smartphone' ,N'LENOVO TABLET' ,N'Tablet Smartphone' ,N'LENOVO TABLET'),
(N'Tablet Smartphone' ,N'LENOVO TABLET ANDROID' ,N'Tablet Smartphone' ,N'LENOVO TABLET ANDROID'),
(N'Tablet Smartphone' ,N'MEEDY TABLET' ,N'Tablet Smartphone' ,N'MEEDY TABLET'),
(N'Tablet Smartphone' ,N'OPPO TABLET ANDROID' ,N'Tablet Smartphone' ,N'OPPO TABLET ANDROID'),
(N'Tablet Smartphone' ,N'REALME TABLET ANDROID' ,N'Tablet Smartphone' ,N'REALME TABLET ANDROID'),
(N'Tablet Smartphone' ,N'SAMSUNG TABLET' ,N'Tablet Smartphone' ,N'SAMSUNG TABLET'),
(N'Tablet Smartphone' ,N'SAMSUNG TABLET ANDROID' ,N'Tablet Smartphone' ,N'SAMSUNG TABLET ANDROID'),
(N'Tablet Smartphone' ,N'TCL TABLET ANDROID' ,N'Tablet Smartphone' ,N'TCL TABLET ANDROID'),
(N'Tablet Smartphone' ,N'TECNO TABLET ANDROID' ,N'Tablet Smartphone' ,N'TECNO TABLET ANDROID'),
(N'Tablet Smartphone' ,N'TRUE TABLET ANDROID' ,N'Tablet Smartphone' ,N'TRUE TABLET ANDROID'),
(N'Tablet Smartphone' ,N'TRUEMOVE TABLET' ,N'Tablet Smartphone' ,N'TRUEMOVE TABLET'),
(N'Tablet Smartphone' ,N'WORLDTECH TABLET' ,N'Tablet Smartphone' ,N'WORLDTECH TABLET'),
(N'Tablet Smartphone' ,N'XIAOMI TABLET ANDROID' ,N'Tablet Smartphone' ,N'XIAOMI TABLET ANDROID'),
(N'Techgift' ,N'BOX' ,N'Techgift' ,N'BOX'),
(N'Techgift' ,N'DECOR' ,N'Techgift' ,N'DECOR'),
(N'Techgift' ,N'LIFESTYLE GIFT' ,N'Techgift' ,N'LIFESTYLE GIFT'),
(N'Techgift' ,N'REDEMPTION' ,N'Techgift' ,N'REDEMPTION'),
(N'Techgift' ,N'TRAVELLING' ,N'Techgift' ,N'TRAVELLING'),
(N'Thin-Light Notebook' ,N'ACER THIN-LIGHT NOTEBOOK' ,N'Notebook' ,N'Thin-Light Notebook'),
(N'Thin-Light Notebook' ,N'ASUS THIN-LIGHT NOTEBOOK' ,N'Notebook' ,N'Thin-Light Notebook'),
(N'Thin-Light Notebook' ,N'DELL THIN-LIGHT NOTEBOOK' ,N'Notebook' ,N'Thin-Light Notebook'),
(N'Thin-Light Notebook' ,N'HP THIN-LIGHT NOTEBOOK' ,N'Notebook' ,N'Thin-Light Notebook'),
(N'Thin-Light Notebook' ,N'HUAWEI THIN-LIGHT NOTEBOOK' ,N'Notebook' ,N'Thin-Light Notebook'),
(N'Toys' ,N'AI TOYS' ,N'Toys' ,N'AI TOYS'),
(N'Toys' ,N'EDUCATION TOYS' ,N'Toys' ,N'EDUCATION TOYS'),
(N'Toys' ,N'INNOVATION TOYS' ,N'Toys' ,N'INNOVATION TOYS'),
(N'Toys' ,N'KID SCOOTER' ,N'Toys' ,N'KID SCOOTER'),
(N'Toys' ,N'KID SCOOTER ACCESSORIES' ,N'Toys' ,N'KID SCOOTER ACCESSORIES'),
(N'Toys' ,N'ROBOT' ,N'Toys' ,N'ROBOT'),
(N'Toys' ,N'TOYS' ,N'Toys' ,N'TOYS'),
(N'UPS' ,N'NULL' ,N'UPS' ,N'NULL'),
(N'UPS' ,N'-' ,N'UPS' ,N'-'),
(N'UPS' ,N'.' ,N'UPS' ,N'.'),
(N'UPS' ,N'0-5000' ,N'UPS' ,N'0-5000'),
(N'UPS' ,N'5001-10000' ,N'UPS' ,N'5001-10000'),
(N'UPS' ,N'HOME USE UPS' ,N'UPS' ,N'HOME USE UPS'),
(N'UPS' ,N'UPS' ,N'UPS' ,N'UPS'),
(N'Xiaomi Eco' ,N'GADGET' ,N'Xiaomi Eco' ,N'GADGET'),
(N'Xiaomi Eco' ,N'MAEWANG XIAOMI ECO' ,N'Xiaomi Eco' ,N'MAEWANG XIAOMI ECO'),
(N'Xiaomi Eco' ,N'SMARTWATCH ACCESSORIES' ,N'Xiaomi Eco' ,N'SMARTWATCH ACCESSORIES'),
(N'Xiaomi Eco' ,N'XIAOMI ACCESSORIES' ,N'Xiaomi Eco' ,N'XIAOMI ACCESSORIES'),
(N'Xiaomi Eco' ,N'XIAOMI ACCESSORIESESSORIES' ,N'Xiaomi Eco' ,N'XIAOMI ACCESSORIESESSORIES'),
(N'Xiaomi Eco' ,N'XIAOMI ADAPTERS' ,N'Xiaomi Eco' ,N'XIAOMI ADAPTERS'),
(N'Xiaomi Eco' ,N'XIAOMI APPLIANCE' ,N'Xiaomi Eco' ,N'XIAOMI APPLIANCE'),
(N'Xiaomi Eco' ,N'XIAOMI AUDIO' ,N'Xiaomi Eco' ,N'XIAOMI AUDIO'),
(N'Xiaomi Eco' ,N'XIAOMI GADGET' ,N'Xiaomi Eco' ,N'XIAOMI GADGET'),
(N'Xiaomi Eco' ,N'XIAOMI HEALTH' ,N'Xiaomi Eco' ,N'XIAOMI HEALTH'),
(N'Xiaomi Eco' ,N'XIAOMI HOME AUTOMATION' ,N'Xiaomi Eco' ,N'XIAOMI HOME AUTOMATION'),
(N'Xiaomi Eco' ,N'XIAOMI LIFESTYLE' ,N'Xiaomi Eco' ,N'XIAOMI LIFESTYLE'),
(N'Xiaomi Eco' ,N'XIAOMI MONITOR' ,N'Xiaomi Eco' ,N'XIAOMI MONITOR'),
(N'Xiaomi Eco' ,N'XIAOMI NETWORK' ,N'Xiaomi Eco' ,N'XIAOMI NETWORK'),
(N'Xiaomi Eco' ,N'XIAOMI PERSONAL CARE' ,N'Xiaomi Eco' ,N'XIAOMI PERSONAL CARE'),
(N'Xiaomi Eco' ,N'XIAOMI PET' ,N'Xiaomi Eco' ,N'XIAOMI PET'),
(N'Xiaomi Eco' ,N'XIAOMI POWER BANK' ,N'Xiaomi Eco' ,N'XIAOMI POWER BANK'),
(N'Xiaomi Eco' ,N'XIAOMI POWERBANK' ,N'Xiaomi Eco' ,N'XIAOMI POWERBANK'),
(N'Xiaomi Eco' ,N'XIAOMI SMART DEVICE' ,N'Xiaomi Eco' ,N'XIAOMI SMART DEVICE'),
(N'Xiaomi Eco' ,N'XIAOMI TRAVEL' ,N'Xiaomi Eco' ,N'XIAOMI TRAVEL'),
(N'Xiaomi Eco' ,N'XIAOMI TV' ,N'Xiaomi Eco' ,N'XIAOMI TV'),
(N'ทรัพย์สิน' ,N'NULL' ,N'Asset' ,N'NULL'),
(N'ทรัพย์สิน' ,N'ADAPTER' ,N'Asset' ,N'ADAPTER'),
(N'ทรัพย์สิน' ,N'CCTV' ,N'Asset' ,N'CCTV'),
(N'ทรัพย์สิน' ,N'HAND PALLET TRUCKS' ,N'Asset' ,N'HAND PALLET TRUCKS'),
(N'ทรัพย์สิน' ,N'HEADSET' ,N'Asset' ,N'HEADSET'),
(N'ทรัพย์สิน' ,N'LINE MOBILE' ,N'Asset' ,N'LINE MOBILE'),
(N'ทรัพย์สิน' ,N'MACBOOK' ,N'Asset' ,N'MACBOOK'),
(N'ทรัพย์สิน' ,N'MARKETING' ,N'Asset' ,N'MARKETING'),
(N'ทรัพย์สิน' ,N'MEDIA PLAYER' ,N'Asset' ,N'MEDIA PLAYER'),
(N'ทรัพย์สิน' ,N'MONITOR TV' ,N'Asset' ,N'MONITOR TV'),
(N'ทรัพย์สิน' ,N'PLASTIC HOOK FOR DISPLAY' ,N'Asset' ,N'PLASTIC HOOK FOR DISPLAY'),
(N'ทรัพย์สิน' ,N'PVC HANG TABS' ,N'Asset' ,N'PVC HANG TABS'),
(N'ทรัพย์สิน' ,N'SERVER' ,N'Asset' ,N'SERVER'),
(N'ทรัพย์สิน' ,N'SPEAKER' ,N'Asset' ,N'SPEAKER'),
(N'ทรัพย์สิน' ,N'STACKER' ,N'Asset' ,N'STACKER'),
(N'ทรัพย์สิน' ,N'TABLE' ,N'Asset' ,N'TABLE'),
(N'ทรัพย์สิน' ,N'เก้าอี้บาร์สูง' ,N'Asset' ,N'เก้าอี้บาร์สูง'),
(N'ทรัพย์สิน' ,N'ขาแขวนวีดีโอวอล' ,N'Asset' ,N'ขาแขวนวีดีโอวอล'),
(N'ทรัพย์สิน' ,N'เครื่องจักร' ,N'Asset' ,N'เครื่องจักร'),
(N'ทรัพย์สิน' ,N'เครื่องนับธนบัตร' ,N'Asset' ,N'เครื่องนับธนบัตร'),
(N'ทรัพย์สิน' ,N'เครื่องแพ็คสายรัดกล่อง' ,N'Asset' ,N'เครื่องแพ็คสายรัดกล่อง'),
(N'ทรัพย์สิน' ,N'เครื่องยิงบาร์โค้ด' ,N'Asset' ,N'เครื่องยิงบาร์โค้ด'),
(N'ทรัพย์สิน' ,N'จอโปรเจคเตอร์' ,N'Asset' ,N'จอโปรเจคเตอร์'),
(N'ทรัพย์สิน' ,N'ชั้นวางโชว์' ,N'Asset' ,N'ชั้นวางโชว์'),
(N'ทรัพย์สิน' ,N'ตู้สาขา PABX' ,N'Asset' ,N'ตู้สาขา PABX'),
(N'ทรัพย์สิน' ,N'โต๊ะรับแขก' ,N'Asset' ,N'โต๊ะรับแขก'),
(N'ทรัพย์สิน' ,N'โทรศัพท์มือถือ' ,N'Asset' ,N'โทรศัพท์มือถือ'),
(N'ทรัพย์สิน' ,N'บันไดอลูมิเนียม' ,N'Asset' ,N'บันไดอลูมิเนียม'),
(N'ทรัพย์สิน' ,N'รถยกสูง' ,N'Asset' ,N'รถยกสูง'),
(N'ทรัพย์สิน' ,N'เสื้อยูนิฟอร์ม' ,N'Asset' ,N'เสื้อยูนิฟอร์ม'),
(N'ทรัพย์สิน' ,N'อุปกรณ์กันขโมย' ,N'Asset' ,N'อุปกรณ์กันขโมย'),
(N'รายการส่งเสริมการขาย' ,N'NULL' ,N'Sales Promotion' ,N'NULL'),
(N'รายการส่งเสริมการขาย' ,N'APPLE' ,N'Sales Promotion' ,N'APPLE'),
(N'รายการส่งเสริมการขาย' ,N'BAG' ,N'Sales Promotion' ,N'BAG'),
(N'รายการส่งเสริมการขาย' ,N'BTB' ,N'Sales Promotion' ,N'BTB'),
(N'รายการส่งเสริมการขาย' ,N'CAMPAIGN' ,N'Sales Promotion' ,N'CAMPAIGN'),
(N'รายการส่งเสริมการขาย' ,N'CASHBACK' ,N'Sales Promotion' ,N'CASHBACK'),
(N'รายการส่งเสริมการขาย' ,N'DIY' ,N'Sales Promotion' ,N'DIY'),
(N'รายการส่งเสริมการขาย' ,N'E-COMMERCE' ,N'Sales Promotion' ,N'E-COMMERCE'),
(N'รายการส่งเสริมการขาย' ,N'MEMBER' ,N'Sales Promotion' ,N'MEMBER'),
(N'รายการส่งเสริมการขาย' ,N'OTHER' ,N'Sales Promotion' ,N'OTHER'),
(N'รายการส่งเสริมการขาย' ,N'PREBOOK' ,N'Sales Promotion' ,N'PREBOOK'),
(N'รายการส่งเสริมการขาย' ,N'PREMIUM' ,N'Sales Promotion' ,N'PREMIUM'),
(N'รายการส่งเสริมการขาย' ,N'PREMIUM ม่านบังแดด' ,N'Sales Promotion' ,N'PREMIUM ม่านบังแดด'),
(N'รายการส่งเสริมการขาย' ,N'PREORDER' ,N'Sales Promotion' ,N'PREORDER'),
(N'รายการส่งเสริมการขาย' ,N'PROMOTIONSET' ,N'Sales Promotion' ,N'PROMOTIONSET'),
(N'รายการส่งเสริมการขาย' ,N'REDEEM' ,N'Sales Promotion' ,N'REDEEM'),
(N'รายการส่งเสริมการขาย' ,N'TRAD IN' ,N'Sales Promotion' ,N'TRAD IN'),
(N'รายการส่งเสริมการขาย' ,N'TRADEUP' ,N'Sales Promotion' ,N'TRADEUP'),
(N'รายการส่งเสริมการขาย' ,N'WALKIN' ,N'Sales Promotion' ,N'WALKIN'),
(N'รายการส่งเสริมการขาย' ,N'บัตรกำนัล' ,N'Sales Promotion' ,N'บัตรกำนัล'),
(N'รายการส่งเสริมการขาย' ,N'ผ่อน 0%' ,N'Sales Promotion' ,N'ผ่อน 0%'),
(N'รายการส่งเสริมการขาย' ,N'หมอนหัวใจ' ,N'Sales Promotion' ,N'หมอนหัวใจ')

) as T (ITEC_CategoryName_RAW, ITEC_SubCategoryName_RAW, CLEAN_CATEGORY, CLEAN_SUB_CATEGORY)
