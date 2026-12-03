# D365 PROJECT_1 - Lookups

> **สร้างอัตโนมัติ** · ตาราง lookup เล็ก (≤ 500 แถว) ทั้งตาราง ไม่รวมคอลัมน์ข้อมูลส่วนบุคคล · ไฟล์เต็ม `_data/lookups/`
> ใช้แปลรหัส (สถานะ · ประเภท · ยี่ห้อ · ธนาคาร …) โดยไม่ต้องต่อฐาน · แสดงสูงสุด 40 แถว / 8 คอลัมน์แรกต่อตาราง

### `dbo.FO_GROUPCATE_MASTER` · 71 แถว

| FINANCIALDIMENSION | GroupCategoryID | GroupCategoryName |
|---|---|---|
| GroupCategory | 004 | Mac |
| GroupCategory | 006 | Apple Case & Protection |
| GroupCategory | 043 | ทรัพย์สิน |
| GroupCategory | 044 | รายการส่งเสริมการขาย |
| GroupCategory | 050 | Other |
| GroupCategory | 052 | Trad In |
| GroupCategory | 058 | Audio & Visual Demo |
| GroupCategory | 1001 | Small Appliance |
| GroupCategory | 503 | Spare Parts |
| GroupCategory | 712 | BTB DEMO |
| GroupCategory | 003 | iPod |
| GroupCategory | 005 | Apple Watch |
| GroupCategory | 014 | Gaming Gear |
| GroupCategory | 054 | DEMO APPLIANCE |
| GroupCategory | 900 | Cloud |
| GroupCategory | 001 | iPhone |
| GroupCategory | 008 | Apple Care |
| GroupCategory | 030 | Demo Smartphone |
| GroupCategory | 035 | Banana Sure |
| GroupCategory | 040 | Service |
| GroupCategory | 045 | Premium |
| GroupCategory | 046 | Printer |
| GroupCategory | 057 | Audio & Visual |
| GroupCategory | 705 | BTB(APPLE) |
| GroupCategory | 901 | Agreement Type |
| GroupCategory | 905 | Services |
| GroupCategory | 009 | DIY |
| GroupCategory | 027 | Demo Apple |
| GroupCategory | 033 | Smile |
| GroupCategory | 034 | Apple Service |
| GroupCategory | 039 | Promo Operator |
| GroupCategory | 049 | Mobile Phone |
| GroupCategory | 002 | iPad |
| GroupCategory | 010 | Notebook |
| GroupCategory | 019 | Gadget |
| GroupCategory | 023 | IT Accessories |
| GroupCategory | 025 | Network |
| GroupCategory | 026 | External Harddrive |
| GroupCategory | 031 | Demo Tablet |
| GroupCategory | 032 | Desktop |

_(ตัด · ทั้งหมด 71 แถว × 3 คอลัมน์)_

### `dbo.FO_GROUPCATEGORY_MASTER` · 237 แถว

| FO_GroupCategory_Id | FO_GroupCategory_name | Itec_GROUPCATEGORY_ID | Itec_GROUPCATEGORY_Name |
|---|---|---|---|
|  |  | 1.0 | Apple Group |
|  |  | 6.0 | Hardware (DIY) |
|  |  | 8.0 | Monitor |
|  |  | 9.0 | Storage & Memory Card |
|  |  | 10.0 | Headphone & Speaker &Microphone |
|  |  | 13.0 | Cable and Adaptor |
|  |  | 14.0 | Mouse and Keyboard |
|  |  | 15.0 | Computer Accessory |
|  |  | 17.0 | Case and Film |
|  |  | 18.0 | Photo & VDO |
|  |  | 19.0 | Sport Tech |
|  |  | 20.0 | Health and fitness |
|  |  | 21.0 | Security |
|  |  | 23.0 | Lifestyle & Gadgets |
|  |  | 24.0 | Gift idea (House Brand) |
|  |  | 26.0 | Project and Other |
|  |  | 28.0 | สินค้า by Order |
|  |  | 30.0 | Sim Card |
|  |  | 31.0 | Insurance |
|  |  | 34.0 | Solar |
|  |  | 35.0 | Retail New (ธีระพงศ์) |
|  |  | 36.0 | Retail Donut |
|  |  | 37.0 | Retail Reserve1 |
|  |  | 38.0 | Retail Pang |
|  |  | 39.0 | Dul |
|  |  | 40.0 | Retail Arm |
|  |  | 41.0 | Retail Tunt |
|  |  | 42.0 | Retail Tle |
|  |  | 43.0 | Retail Pam |
|  |  | 44.0 | Retail Korn |
|  |  | 45.0 | Retail Tee |
|  |  | 46.0 | Retail Reserve2 |
|  |  | 47.0 | Bow |
|  |  | 48.0 | Kwan(แทน) |
|  |  | 49.0 | Boyd |
|  |  | 50.0 | Kwan |
|  |  | 51.0 | Smartphone - P Pook |
|  |  | 52.0 | Joke |
|  |  | 53.0 | BTB All |
|  |  | 54.0 | Noey |

_(ตัด · ทั้งหมด 237 แถว × 4 คอลัมน์)_

### `dbo.FO_GROUPCATEGORY_MASTER_v2` · 219 แถว

| FO_GROUPCATEGORY_Id | FO_GROUPCATEGORY_name | Itec_GROUPCATEGORY_ID | Itec_GROUPCATEGORY_Name |
|---|---|---|---|
| 000 | Common |  |  |
| 001 | iPhone |  |  |
| 002 | iPad |  |  |
| 003 | iPod |  |  |
| 004 | Mac |  |  |
| 005 | Apple Watch |  |  |
| 006 | Apple Case & Protection |  |  |
| 007 | Apple Acc for iPad & iPhone |  |  |
| 008 | Apple Care |  |  |
| 009 | DIY |  |  |
| 010 | Notebook | 4.0 | Notebook |
| 011 | Tablet | 3.0 | Tablet |
| 012 | Smartphone | 2.0 | Smartphone |
| 013 | Software | 12.0 | Software |
| 014 | Gaming Gear | 7.0 | Gaming Gear |
| 015 | BTB |  |  |
| 016 | Headphone |  |  |
| 017 | Cases |  |  |
| 018 | Film for Mobile and Tablet |  |  |
| 019 | Gadget |  |  |
| 020 | Smartwatch |  |  |
| 021 | Smart Living |  |  |
| 022 | Xiaomi Eco |  |  |
| 023 | IT Accessories |  |  |
| 024 | Mobile and Tablet Accessory | 16.0 | Mobile and Tablet Accessory |
| 025 | Network | 11.0 | Network |
| 026 | External Harddrive |  |  |
| 027 | Demo Apple |  |  |
| 028 | Demo BTB |  |  |
| 029 | Demo Notebook |  |  |
| 030 | Demo Smartphone |  |  |
| 031 | Demo Tablet |  |  |
| 032 | Desktop | 5.0 | Desktop |
| 033 | Smile |  |  |
| 034 | Apple Service |  |  |
| 035 | Banana Sure | 27.0 | Banana Sure |
| 036 | Product by Order |  |  |
| 037 | Project Sale |  |  |
| 038 | Projector |  |  |
| 039 | Promo Operator |  |  |

_(ตัด · ทั้งหมด 219 แถว × 4 คอลัมน์)_

[[DB Catalog]] · [[D365 PROJECT_1 - Schema Reference]]
