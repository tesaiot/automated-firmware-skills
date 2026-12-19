# ข้อมูลและหลักฐานฮาร์ดแวร์

[English](README.md)

ข้อมูลที่ตรวจแล้วและใช้กับเฟิร์มแวร์อยู่ใน [เอกสาร AI Kit](../../.claude/skills/psoc-e84-ai-kit/boards/kit-pse84-ai/README.md) และ [เอกสาร TESAIoT](../../.claude/skills/qwa309/boards/tesaiot/README.md) ส่วน [ผลตรวจภาพผังขา rev1](tesaiot-pinout-crosscheck.th.md) เปรียบเทียบ SDK ผังวงจร BSP และผล bench รายขา พร้อมคำถามที่ยังเปิดอยู่

## แหล่งข้อมูล

| รหัส | เอกสาร | ใช้อ้างอิง |
| --- | --- | --- |
| UG | [คู่มือ Infineon KIT_PSE84_AI 002-41506 Rev *B](https://www.infineon.com/assets/row/public/documents/30/44/infineon-kit-pse84-ai-user-guide-usermanual-en.pdf) | อุปกรณ์ ขั้วต่อ และที่อยู่ของ AI Kit |
| RN / QSG | Release notes และ quick start ในชุดเอกสาร Infineon เดียวกัน | รุ่นบอร์ด เช่น Rev *A ใช้กล้อง USB แทน DVP และข้อกำหนด MTB ≥ 3.5 |
| BSP | [Infineon TARGET_KIT_PSE84_AI](https://github.com/Infineon/TARGET_KIT_PSE84_AI) · `config/design.modus` | การตั้งขา alias และการเริ่มต้นที่ generate ใน BSP |
| Zephyr | [เอกสารบอร์ด KIT_PSE84_AI](https://docs.zephyrproject.org/latest/boards/infineon/kit_pse84_ai/doc/index.html) | สัญญาณนาฬิกาและแหล่งบูต |
| SDK | [TESAIoT Dev Kit SDK](https://github.com/tesaiot/tesaiot-pse84-devkit-sdk) · `bento_libs/claw/kit-tesaiot-pse84-ai/` | แหล่งอ้างอิงขา บัส ที่อยู่ และชื่อชิ้นส่วนของโครงการ |
| SDK web | [เว็บไซต์ TESAIoT Dev Kit SDK](https://tesaiot.github.io/tesaiot-pse84-devkit-sdk/) | ภาพรวมและตัวอย่าง ส่วนการแมปและชื่อให้ตรวจจาก SDK firmware กับเอกสารบอร์ด |
| Examples | [ตัวอย่าง Infineon PSOC Edge](https://github.com/orgs/Infineon/repositories?q=mtb-example-psoc-edge) | โค้ดตัวอย่าง ใช้ `examples.sh` ดูรายการสำหรับ BSP |

## เมื่อข้อมูลต่างกัน

ใช้การแมปและชื่อจากเฟิร์มแวร์ TESAIoT SDK ตามที่บันทึกในเอกสารบอร์ด ใช้ BSP ผังวงจร และคู่มือ Infineon ประกอบการตรวจการตั้งค่ากับบริบทฮาร์ดแวร์ บันทึกผลที่พบต่างบนบอร์ดจริงพร้อมรุ่น เงื่อนไข และวันที่ หากยังไม่ทราบขาให้ยืนยันก่อนนำไปใช้ในเฟิร์มแวร์ [นโยบายโครงการ](../../CLAUDE.md)

| อินพุต | ชื่อใน SDK หรือเฟิร์มแวร์ | ขา | ป้ายบนบอร์ดที่ตรวจจริง |
| --- | --- | --- | --- |
| ปุ่มผู้ใช้ AI Kit | USER Button 1 (`USER_BTN1`) โดย SDK ระบุป้าย SW2 | P7.0 | SW1 คู่มือ Infineon Rev *B ใช้ SW1 เช่นกันและระบุว่า SW2 คือ reset |
| ปุ่มผู้ใช้ตัวแรกของ QWA309 | SW4 | P17.5 | SW5 บน rev1 |
| ปุ่มผู้ใช้ตัวที่สองของ QWA309 | SW5 | P17.7 | SW6 บน rev1 |

ใช้ชื่อ SDK และหมายเลขขาในคำแนะนำเกี่ยวกับเฟิร์มแวร์ เมื่อต้องให้ผู้ทดสอบกดปุ่มบนบอร์ด ให้ระบุป้ายที่เห็นจริงด้วย [เอกสาร AI Kit](../../.claude/skills/psoc-e84-ai-kit/boards/kit-pse84-ai/README.md) · [เอกสาร TESAIoT](../../.claude/skills/qwa309/boards/tesaiot/README.md)

ดูการนำข้อมูลบอร์ดไปเลือกคอมโพเนนต์ เขียนแอป และสร้างหลักฐานทดสอบ [คู่มือจากฮาร์ดแวร์ถึงแอป](../firmware-reference.th.md)
