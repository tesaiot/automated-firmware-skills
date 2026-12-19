# ผลทบทวนสถาปัตยกรรมซอฟต์แวร์ TESAIoT

[English](architecture-review.md)

ตรวจเมื่อ 18 ธันวาคม 2026 บน `qwa309-gate-fixes` ที่ `7dea3cf` และเอกสารใน checkout ครั้งนั้น ครอบคลุมเครื่องมือพีซี กฎการประกอบ จุดเริ่มต้น C และหลักฐานการตรวจที่ผ่านมา [สถาปัตยกรรมซอฟต์แวร์](software-architecture.th.md)

การปรับเอกสารเมื่อ 19 ธันวาคม 2026 ชี้จาก README ไปยังเอกสารบอร์ด และอธิบายเงื่อนไขสวิตช์แยกตามคอมโพเนนต์ การตัดสินใจวันนั้นกำหนดให้ใช้ชื่อจาก SDK firmware และบันทึกป้าย rev1 ที่พบจริงควบคู่กัน ผลด้านล่างอ้างถึง snapshot ที่ตรวจ [นโยบายแหล่งข้อมูลฮาร์ดแวร์](hardware/README.th.md) · [คู่มือจากฮาร์ดแวร์ถึงแอป](firmware-reference.th.md)

## ข้อค้นพบ

| ระดับ | ข้อค้นพบและผลกระทบ | งานต่อ |
| --- | --- | --- |
| สูง | **Preflight ยอมรับ IPC ที่ซอร์สแอปใช้ไม่ได้** เมื่อเพิ่ม `ipc-none` ให้ `dual-core-ipc` ตัวเลือกเริ่มต้น `ipc-mailbox` จะถูกตัดออก ทั้งการเลือก variant และการตรวจคอมโพเนนต์ผ่าน แต่จุดเริ่มต้นสองคอร์ยัง include `ipc_client.h` และ `ipc_mailbox.h` จาก mailbox จึงคาดว่าคอมไพล์จะขาด header [Resolver](../.claude/skills/pse84-firmware/scripts/components.py) · [ซอร์สแอป](../.claude/skills/pse84-firmware/templates/dual-core-ipc/) · [Manifest](../.claude/skills/pse84-firmware/exec_templates/ipc-none/component.json) | ประกาศข้อกำหนด IPC ของเทมเพลตสองคอร์ ตรวจในตัวสร้างโปรเจกต์และ wizard และเพิ่มกรณีปฏิเสธ `dual-core-ipc` คู่กับ `ipc-none` |
| กลาง | **การสร้างแอปแบบปกติใช้ BSP ต่างรุ่นได้** โปรไฟล์ระบุ 1.4.0 แต่ bring-up พฤศจิกายนใช้ 1.5.0.1211 เส้นทางสร้างแบบคอมโพเนนต์ให้ Project Creator เพียง board ID โดยไม่ระบุ commit รุ่นไม่ตรงจะแจ้งเตือน ส่วนแฮช design ไม่ตรงจะหยุดเมื่อมี overlay เครื่องสองเครื่องจึงอาจดึงคนละ revision โหมดตัวอย่างผู้ผลิตระบุ commit [โปรไฟล์ AI Kit](../.claude/skills/psoc-e84-ai-kit/boards/kit-pse84-ai/board.env) · [สคริปต์สร้าง](../.claude/skills/pse84-firmware/scripts/new_app.sh) · [ผลทดสอบพฤศจิกายน](../.claude/skills/qwa309/boards/tesaiot/README.md#verification-log) | ทดสอบชุดฮาร์ดแวร์แล้วกำหนด BSP ที่รองรับ หากต้องการผลซ้ำข้ามเครื่องให้ตรึงรุ่นและตรวจ revision ในหลักฐาน build |
| กลาง | **กฎเจ้าของ SCB5 ตรวจการประกอบได้ ส่วนบอร์ดจริงมีเงื่อนไขเพิ่ม** แอปจอกับ LED matrix รุ่น CM33 ชน SCB5 และขาสองขา รุ่น CM55 ผ่านและใช้เจ้าของบัสรายเดียว `scb5-lock` ยัง planned และประกาศจัดการเฉพาะ SCB5 บอร์ด QWA309 ต้องเปิด CS select เพื่อใช้ CapSense แต่บางบอร์ดบัสจะค้างต่ำ [Lock](../.claude/skills/pse84-firmware/exec_templates/scb5-lock/component.json) · [CapSense](../.claude/skills/qwa309/bsp_templates/qwa309-capsense/component.json) · [เอกสารบอร์ด](../.claude/skills/qwa309/boards/tesaiot/README.md) | ใช้เจ้าของ SCB5 คอร์เดียว ทดสอบ matrix และ CapSense รุ่น CM55 บนบอร์ดเป้าหมาย บันทึกตำแหน่งสวิตช์ การตอบบัส และผลฟังก์ชันแยกกัน |
| กลาง | **ข้อมูลบอร์ดใน README ณ เวลาตรวจตามหลังเอกสารบอร์ด** README ระบุว่าต้องเปิด CS select สำหรับ I²C บอร์ดฐาน และใช้ชื่อปุ่มแบบก่อนหน้า เอกสาร QWA309 บันทึกว่าอุปกรณ์บางตัวตอบขณะปิด CS select และป้ายปุ่ม rev1 คือ SW5/SW6 หากใช้คำแนะนำเดิม จอกับ touch อาจหยุดตอบบนบอร์ดที่บัสค้าง [README ปัจจุบัน](../README.th.md) · [บันทึกบอร์ด](../.claude/skills/qwa309/boards/tesaiot/README.md) | ชี้ไปยังเอกสารบอร์ดและเงื่อนไขสวิตช์ของคอมโพเนนต์สำหรับ SCB5 กับกล้อง |
| ต่ำ | **มีโมเดลที่ resolver รู้จักมากกว่าที่เทมเพลตมีซอร์สรองรับ** CM33 FreeRTOS ใช้ได้ใน `rtos-dual` แต่เทมเพลต CM33-only ทั้งเจ็ดตัวใช้ bare metal ผลเลือก CM33 FreeRTOS สำหรับ `blink` ถูกปฏิเสธตามคาด ส่วน CM55-only ยัง planned และไม่มีเทมเพลตประกาศใช้งาน [เทมเพลต](../.claude/skills/pse84-firmware/templates/) · [งานค้าง](jobs-to-be-done.th.md) | อธิบายการรองรับแยกตาม variant เมื่อเพิ่มตัวเลือกให้เพิ่ม C entry point และ UART spec |

## ผลตรวจ offline ในการทบทวนครั้งนั้น

| การตรวจ | ผล |
| --- | --- |
| Self-test ของ board gate | ที่ `7dea3cf` ผ่าน 26/26 เมื่อตรวจเอกสารและรันซ้ำที่ `1068cd2` ผ่าน 28/28 |
| Variant เริ่มต้นและคอมโพเนนต์ทุกเทมเพลตบนทั้งสองบอร์ด | TESAIoT ผ่าน 11/11 ส่วน AI Kit เปล่าผ่าน 10/11 และปฏิเสธ `qwa309-io` ตามคาด ผลนี้ครอบคลุมการเลือก variant และ resolve คอมโพเนนต์ |
| จอร่วมกับ QWA309 matrix | รุ่น CM33 ถูกปฏิเสธเพราะ SCB5, P17.0 และ P17.1 รุ่น CM55 ประกอบผ่าน |
| `dual-core-ipc` กับ `ipc-none` | Preflight ทั้งคู่ยอมรับ แต่ซอร์สยัง include header ของ mailbox |
| `blink` กับ CM33 FreeRTOS | การเลือก variant ปฏิเสธตัวเลือกที่เทมเพลตไม่รองรับ |

หลักฐานชุดนี้มาจาก Python preflight และตรวจซอร์ส การสร้างด้วย ModusToolbox การคอมไพล์ แฟลช และทดสอบบนบอร์ดอยู่นอกขอบเขตของการทบทวนนี้

## หลักฐาน build และฮาร์ดแวร์ที่บันทึกไว้

| วันที่ | ระบบที่ทดสอบ | ผลที่บันทึก |
| --- | --- | --- |
| 10–11 ตุลาคม 2026 | FreeRTOS mailbox สองคอร์และ LVGL แบบ bare metal บน TESAIoT | `rtos-dual` ผ่าน 11/11, `lvgl-demo` ผ่าน UART 9/9 และ `lvgl-ui-app` ที่สร้างจากสเปกผ่าน UART 26/26 มีการบันทึกการสังเกตจอและสัมผัสแยก [Mailbox manifest](../.claude/skills/pse84-firmware/exec_templates/ipc-mailbox/component.json) · [LVGL manifest](../.claude/skills/pse84-firmware/func_templates/lvgl-ui/component.json) · [บันทึกการทดสอบบอร์ด](../.claude/skills/qwa309/boards/tesaiot/README.md#verification-log) |
| 18 พฤศจิกายน 2026 | QWA309 บน BSP 1.5.0 ได้แก่ `qwa309-io` + `qwa309-led-matrix` บน CM33 และ `lvgl-demo` + `qwa309-capsense-cm55` + `qwa309-led-matrix-cm55` บน CM55 | Build และลงนามผ่านโดยไม่มี warning ผลรันบนบอร์ดของ build พฤศจิกายนยังรอตรวจ หลักฐานตุลาคมครอบคลุม slider raw5 บน CM33 ของหนึ่งบอร์ด ส่วน frame3 ยังไม่ยืนยัน [รายงาน clean-room](../.claude/skills/cleanroom-test/reports/2026-11-18-qwa309.md) · [CapSense manifest](../.claude/skills/qwa309/bsp_templates/qwa309-capsense/component.json) |
| 19 พฤศจิกายน 2026 | Bring-up TESAIoT บน BSP 1.5.0.1211 | ผล UART คือ `hello-world` 9/9, `blink` 6/6 และ `push-to-light` 15/16 มีการสังเกตแยกเพื่อยืนยันว่า LED1 กะพริบ QWA309 SW5 (P17.7 ป้าย SW6 บน rev1) อ่านค่าต่ำขณะต่อกล้อง DVP การกด `USER_BTN1` (P7.0 ป้าย SW1 บนบอร์ดที่ทดสอบ) และ QWA309 SW4 (P17.5 ป้าย SW5 บน rev1) ไม่เกิด `EVT` ประเด็นนี้ยังเปิดอยู่ [บันทึก TESAIoT](../.claude/skills/qwa309/boards/tesaiot/README.md#verification-log) |

Manifest ใช้สถานะ `planned`, `built`, `verified` ให้ตีความผลตามบอร์ด คอร์ BSP และขอบเขตที่บันทึกไว้ การประกอบผ่านยืนยันเงื่อนไขที่ประกาศ การ build ผ่านได้อิมเมจ และการทดสอบบนบอร์ดยืนยันพฤติกรรมภายใต้เงื่อนไขที่บันทึก [คู่มือคอมโพเนนต์](../.claude/skills/pse84-firmware/reference/components.md)
