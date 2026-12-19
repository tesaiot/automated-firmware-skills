# คู่มือเฟิร์มแวร์จากฮาร์ดแวร์ถึงแอป

[English](firmware-reference.md)

ใช้คู่มือนี้ค้นหาต้นทางข้อมูลขาและค่าในเฟิร์มแวร์ ติดตามเส้นทางข้อมูล และเลือกเทมเพลตสำหรับ build หรือต่อยอด ดูภาพรวมระบบใน [สถาปัตยกรรมซอฟต์แวร์](software-architecture.th.md)

## ตำแหน่งของข้อมูลและการตั้งค่า

| ชั้น | แหล่งข้อมูล | สิ่งที่ชั้นถัดไปใช้ |
| --- | --- | --- |
| บอร์ดและการต่อสาย | [เอกสาร AI Kit](../.claude/skills/psoc-e84-ai-kit/boards/kit-pse84-ai/README.md) และ [เอกสาร TESAIoT](../.claude/skills/qwa309/boards/tesaiot/README.md) พร้อม SDK firmware และ BSP ที่อ้างถึง | Board ID, ขา บัส ที่อยู่ ข้อจำกัดทางไฟฟ้า สวิตช์ อุปกรณ์ และผลทดสอบที่ลงวันที่ |
| Pack และโปรไฟล์ | `pack.json`, `parts.json` และ `boards/<id>/board.env` | กลุ่มฮาร์ดแวร์ ID ชิ้นส่วน board define การตั้ง BSP และคอมโพเนนต์เริ่มต้น โดย `tesaiot` สืบทอดจาก `kit-pse84-ai` |
| BSP จากผู้ผลิต | `config/design.modus`, overlay และไฟล์ที่ generate ใน BSP ที่ ModusToolbox นำเข้า | alias ของขา การตั้ง peripheral และซอร์สสำหรับเริ่มระบบ |
| คอมโพเนนต์รองรับบอร์ด | `bsp_templates/<id>/component.json` และ `files/` | C API ของไดรเวอร์ dependency คอร์เจ้าของ การจองทรัพยากร และข้อความเตือนตั้งฮาร์ดแวร์ |
| การทำงานและบริการ | `exec_templates/` และ `func_templates/` | การจัดตาราง บทบาทคอร์ IPC คอนโซล และ LVGL |
| เทมเพลตแอป | `templates/<app>/` ที่มี `main.c` รายการคอมโพเนนต์ และเทสต์ | การเริ่มแอป คำสั่ง รายงานข้อมูล การควบคุม และเกณฑ์ยอมรับ |
| โปรเจกต์ที่สร้างและ bench | `pse84-app.env`, `proj_cm33_s/`, `proj_cm33_ns/`, `proj_cm55/`, เทสต์ และผล build | ค่าที่เลือก combined HEX และหลักฐาน build กับ runtime |

เฟิร์มแวร์ TESAIoT SDK เป็นแหล่งอ้างอิงการแมปและชื่อฮาร์ดแวร์ รวมถึงกรณีที่บอร์ด rev1 ที่ตรวจจริงมีรายละเอียดต่างกัน ให้เก็บผล bench พร้อมรุ่นบอร์ดและเงื่อนไข ใช้ BSP ที่ generate ตรวจการเริ่มต้นของ target ใน build นี้ ส่วนข้อที่ยังไม่ยืนยันในเอกสารตรวจเทียบผังขายังคงเป็นคำถาม [นโยบายแหล่งข้อมูล](hardware/README.th.md) · [การตั้งโปรเจกต์](../.claude/skills/pse84-firmware/reference/project.md)

## เส้นทางอินพุต QWA309 ถึง UART

```mermaid
flowchart TB
    pots["VR1–VR4 · SAR"] --> potsDriver["qwa309-pots"]
    touch["PSoC 4000T · SCB5"] --> bus["i2c-scb5 · CM33_NS"]
    bus --> capDriver["qwa309-capsense"]
    potsDriver --> app["qwa309-io · CM33_NS"]
    capDriver --> app
    app --> uart["KitProg3 UART · POTS / CAPS / EVT"]
    uart --> test["qwa309_io.json"]
    uart --> dashboard["liveview แบบเลือกใช้"]
```

1. **ตรวจวงจรและชื่อ** SDK กำหนด VR1–VR4 เป็น P15.4–P15.7 และ SAR ch 4–7 ป้ายบน PCBA ที่ตรวจสลับ VR1 กับ VR2 ตัวควบคุม CapSense อยู่ที่ `0x08` บน SCB5 และต้องเปิด CS select หากเปิดแล้วบัสค้างต่ำ ให้บันทึกผลนี้แยกจากข้อผิดพลาดของไดรเวอร์ [เอกสาร TESAIoT](../.claude/skills/qwa309/boards/tesaiot/README.md)
2. **เลือกบอร์ดและไดรเวอร์** `qwa309-io` ต้องใช้ `pots` และ `capsense` เลือก `i2c-scb5`, `qwa309-pots`, `qwa309-capsense` และคอนโซล โปรไฟล์ `tesaiot` เพิ่ม `qwa309-board` แอปนี้ใช้ CM33 bare metal และบัส SCB5 มี CM33 เป็นเจ้าของ [เทมเพลต](../.claude/skills/pse84-firmware/templates/qwa309-io/) · [โปรไฟล์ TESAIoT](../.claude/skills/qwa309/boards/tesaiot/board.env)
3. **ตามค่าเข้าแอป** ไดรเวอร์โพเทนชิโอมิเตอร์ส่งค่า ADC ดิบและสถานะพร้อมผ่าน `qwa309_pots.h` ส่วน `qwa309_capsense.h` อ่านข้อมูล 4000T ตามรูปแบบที่รองรับ แอป polling แล้วส่ง `POTS`, `CAPS` และ `EVT` เมื่อค่าเปลี่ยน มีคำสั่ง `pots`, `caps` และ `scan5` สำหรับตรวจสอบ [คอมโพเนนต์ pots](../.claude/skills/qwa309/bsp_templates/qwa309-pots/component.json) · [คอมโพเนนต์ CapSense](../.claude/skills/qwa309/bsp_templates/qwa309-capsense/component.json) · [ซอร์สแอป](../.claude/skills/pse84-firmware/templates/qwa309-io/proj_cm33_ns/main.c)
4. **ตรวจผลตามจุดเชื่อมต่อ** UART spec ตรวจ Board ID การเริ่มไดรเวอร์ การตอบที่อยู่ CapSense และฟิลด์ตัวอย่าง ให้หมุนหรือแตะบนบอร์ดจริงเพื่อยืนยันการตอบสนองภายใต้เงื่อนไขที่บันทึกไว้ ส่วน `liveview.json` ใช้ตั้ง dashboard [ข้อกำหนด UART](../.claude/skills/pse84-firmware/templates/qwa309-io/tests/qwa309_io.json) · [การตั้ง dashboard](../.claude/skills/pse84-firmware/templates/qwa309-io/tests/liveview.json)

อีกตัวอย่างคือ `sensors` ใช้ SCB0 กับ SHT40, DPS368, BMI270 และใช้ I3C กับ BMM350 เทสต์ตรวจ `ENV`, `IMU`, `MAG` การเริ่มไดรเวอร์ และคำสั่งอ่านตัวอย่าง ใช้เป็นแนวทางกำหนดหน่วยและช่วงค่าที่เป็นไปได้ในสัญญาข้อมูลของแอป [เทมเพลต sensors](../.claude/skills/pse84-firmware/templates/sensors/)

## ตารางเทมเพลตแอป

| เทมเพลต | คอร์และโหมด | งานและฮาร์ดแวร์ | UART spec ใต้ `tests/` |
| --- | --- | --- | --- |
| `hello-world` | CM33 bare metal | ทดสอบ UART ขั้นแรกบนทั้งสองบอร์ด | `hello_world.json` |
| `blink` | CM33 bare metal | จังหวะ LED1 และคอนโซลบนทั้งสองบอร์ด | `blink.json` |
| `button-led` | CM33 bare metal | ทดสอบปุ่มและ LED บนทั้งสองบอร์ด | `button_led.json` |
| `push-to-light` | CM33 bare metal | เหตุการณ์จากปุ่มและคำสั่ง LED ผ่าน UART บนทั้งสองบอร์ด | `push_to_light.json` |
| `pin-watch` | CM33 bare metal | ตรวจอินพุต GPIO บนทั้งสองบอร์ด | `pin_watch.json` |
| `sensors` | CM33 bare metal | เซนเซอร์บนโมดูล AI Kit ที่ใช้ได้ทั้งสองบอร์ด | `sensors.json` |
| `qwa309-io` | CM33 bare metal | โพเทนชิโอมิเตอร์และ CapSense บน `tesaiot` ตามเงื่อนไขสวิตช์ | `qwa309_io.json` |
| `dual-core-ipc` | CM33 + CM55 bare metal | ping จาก UART ผ่าน mailbox และ LED บนคอร์ worker ใช้ได้ทั้งสองบอร์ด | `dual_core_ipc.json` |
| `rtos-dual` | CM33 + CM55 FreeRTOS | scheduler แยกคอร์และ mailbox worker บนทั้งสองบอร์ด | `rtos_dual.json` |
| `lvgl-demo` | CM33 + CM55 bare metal | LVGL บน CM55 พร้อมจอ DSI และสัมผัสที่รองรับ | `lvgl_demo.json` |
| `lvgl-ui-app` | CM33 + CM55 bare metal | LVGL ที่สร้างจากสเปก ต้องมีจอและการต่อสายเหมือนแถวก่อน | `ui_app.json` (สร้างอัตโนมัติ) |

ตารางนี้แสดงสิ่งที่เทมเพลตประกาศ ดูตัวเลือกที่รองรับใน `scopes.txt` คอมโพเนนต์ที่เลือกใน `components.txt` และชิ้นส่วนที่ต้องมีใน `requires.txt` หากเทมเพลตมีไฟล์นั้น เทมเพลต LVGL ทั้งคู่ใช้จอ Waveshare DSI 4.3 นิ้วที่ J10 บน AI Kit เปล่าต้องมี J16 สำหรับไฟ 5 V และ I²C ของระบบสัมผัสด้วย บน TESAIoT ให้ตรวจบัส SCB5 ที่ใช้ร่วมกันและสวิตช์ CS select ตามเอกสารบอร์ด ตรวจหลักฐาน build และผล bench จากบันทึกบอร์ด [ซอร์สเทมเพลต](../.claude/skills/pse84-firmware/templates/) · [คอมโพเนนต์จอ](../.claude/skills/psoc-e84-ai-kit/bsp_templates/display-dsi/component.json) · [การออกแบบ UI และ generate](../.claude/skills/ui-designer/SKILL.md)

## ประกอบหรือต่อยอดแอป

เริ่มจากเทมเพลตที่ใกล้เคียงที่สุดและทำตาม [วงจรการพัฒนา](development-lifecycle.th.md) เลือกคอมโพเนนต์ตามคอร์เจ้าของ peripheral แอปจอใช้ `i2c-scb5-cm55` ให้ CM55 เป็นเจ้าของ SCB5 หากเพิ่ม LED matrix หรือ CapSense ของ QWA309 ให้เลือกรุ่น CM55 และตรวจสวิตช์ คงสัญญา mailbox สำหรับแอปสองคอร์ที่เรียกใช้ และเมื่อเพิ่ม variant ให้เพิ่มจุดเริ่มต้น C ปรับ `scopes.txt` กับรายการคอมโพเนนต์ และเขียน UART test สำหรับพฤติกรรมใหม่ [โมเดลการทำงาน](../.claude/skills/pse84-firmware/reference/exec-models.md) · [บัญชีคอมโพเนนต์](components.th.md)
