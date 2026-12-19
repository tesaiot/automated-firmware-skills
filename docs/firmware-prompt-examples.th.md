# ตัวอย่าง prompt สำหรับพัฒนาเฟิร์มแวร์

[English](firmware-prompt-examples.md)

คัดลอก prompt ไปใช้ใน Claude Code หรือ ChatGPT และระบุไฟล์ `SKILL.md` ของกระบวนการพัฒนาเฟิร์มแวร์ เปลี่ยน Board ID ชื่อแอป และพฤติกรรมให้ตรงกับงาน ตัวอย่างระบุเทมเพลตและการตรวจ UART หรือการสังเกตบนบอร์ดที่เกี่ยวข้อง [คู่มือกระบวนการพัฒนาเฟิร์มแวร์](../.claude/skills/pse84-firmware/SKILL.md) · [ตารางเทมเพลต](firmware-reference.th.md)

สำหรับงานที่จะใช้ซ้ำในรีโพซิทอรี ให้เพิ่มข้อความนี้ หากทดลองเฉพาะในเครื่อง ให้แก้ในแอปที่สร้างแล้ว

> หลังตรวจสอบการเปลี่ยนแปลงในแอปที่สร้างแล้ว ให้นำซอร์สและ UART test ที่ใช้ซ้ำกลับไปยังคอมโพเนนต์หรือเทมเพลตที่รับผิดชอบ สร้างแอปใหม่ด้วย `new_app.sh` เพื่อยืนยันว่าการเปลี่ยนแปลงติดไปกับโปรเจกต์ใหม่

หากต้องการผล build สำหรับทดสอบบนบอร์ด ให้เพิ่มข้อความนี้

> รัน preflight และ build เมื่อเครื่องมือพร้อม ระบุบอร์ด แอป และแฮช HEX ก่อนขออนุมัติแฟลช รายงานผล build ผล UART และสิ่งที่สังเกตบนบอร์ดแยกกัน

## ตั้งต้นโปรเจกต์จอแล้วส่งต่อให้ VS Code

> ทำตาม `.claude/skills/pse84-firmware/SKILL.md` ตั้งต้นโปรเจกต์ `display-dev` จาก `lvgl-demo` สำหรับ `tesaiot` พร้อมจอ Waveshare DSI ที่รองรับ ใช้ bare metal ทั้งสองคอร์และ `ipc-mailbox` รวมไดรเวอร์จอและสัมผัสกับมิดเดิลแวร์ LVGL ของเทมเพลต ตรวจโปรเจกต์กับคอมโพเนนต์ แล้วส่งต่อ workspace ของ VS Code ที่สร้าง ระบุไดรเวอร์และมิดเดิลแวร์ที่เลือกกับตำแหน่งซอร์สแอปที่จะพัฒนาต่อ ให้หยุดหลังตั้งต้นโปรเจกต์ เพื่อให้ฉันเขียนแอปและ build เอง

[เทมเพลตจอ](../.claude/skills/pse84-firmware/templates/lvgl-demo/) · [การส่งต่อให้ VS Code](../README.th.md)

## เริ่มทดสอบด้วย hello-world

> สร้าง `hello-dev` จาก `hello-world` สำหรับ `kit-pse84-ai` แบบ CM33 bare metal ให้ build แอปเดิมเป็นผลอ้างอิง แล้วเพิ่มคำสั่ง `version` ที่รายงานรุ่นแอปและ Board ID คงข้อความเริ่มระบบและ heartbeat เดิม เพิ่มการตรวจคำตอบใหม่ใน `tests/hello_world.json` พร้อมคงการตรวจบูตและ heartbeat

[เทมเพลตและเทสต์](../.claude/skills/pse84-firmware/templates/hello-world/)

## ปรับคาบการกะพริบ

> เริ่มจาก `blink` บน `kit-pse84-ai` แบบ CM33 bare metal คงค่าเริ่มต้น 500 ms และเพิ่มคำสั่ง UART `period <ms>` ที่รับจำนวนเต็ม 100 ถึง 2000 ให้ `info` แสดงค่าปัจจุบัน เมื่ออินพุตไม่ถูกต้องให้แจ้งข้อผิดพลาดและคงค่าเดิม เพิ่มกรณีทดสอบใน `tests/blink.json` สำหรับค่าเริ่มต้น การเปลี่ยนค่าที่ถูกต้อง การปฏิเสธค่าที่ผิด และการส่ง `BLINK` ต่อเนื่อง เมื่อมีบอร์ด ให้สังเกต LED1 ที่อัตราใหม่และบันทึกแยกจากผล UART

[เทมเพลตและเทสต์](../.claude/skills/pse84-firmware/templates/blink/)

## นับจำนวนครั้งที่กดปุ่ม

> ใช้ `push-to-light` บน `kit-pse84-ai` แบบ CM33 bare metal ให้นับการกด USER Button 1 หลัง debounce โดยคงการสลับสถานะ LED เพิ่ม `presses?` สำหรับอ่านค่าและ `presses reset` สำหรับล้างค่า เพิ่มกรณีอ่าน ล้าง และตรวจคำสั่ง LED เดิมใน `tests/push_to_light.json` แล้วเพิ่มขั้น interactive ให้กดหนึ่งครั้ง ตรวจ event และยืนยันว่าค่าเพิ่มหนึ่ง

[เทมเพลตและเทสต์](../.claude/skills/pse84-firmware/templates/push-to-light/)

## เพิ่มข้อมูลที่คำนวณจากเซนเซอร์

> ใช้ `sensors` บน `kit-pse84-ai` แบบ CM33 bare metal เพิ่ม `tempavg` ให้รายงานค่าเฉลี่ยอุณหภูมิ SHT40 สี่ค่าล่าสุดที่ใช้ได้เป็นองศาเซลเซียส และตอบ `ERR tempavg not-ready` จนกว่าจะครบสี่ค่า คงรูปแบบ `ENV`, `IMU`, `MAG` และคำสั่งกำหนดการอ่านตัวอย่าง เพิ่มการตรวจคำตอบใน `tests/sensors.json` โดยคงการตรวจเดิม ทดสอบกรณีไม่พร้อมด้วยการควบคุมช่วงเริ่มระบบหรืออินพุตตัวอย่าง เพื่อให้ผลไม่ขึ้นกับจังหวะ UART

[เทมเพลตและเทสต์](../.claude/skills/pse84-firmware/templates/sensors/)

## รายงานเมื่อปุ่มหมุน QWA309 ข้ามเกณฑ์

> เริ่มจาก `qwa309-io` บน `tesaiot` แบบ CM33 bare metal เพิ่ม event เมื่อ SDK VR1 เพิ่มข้าม 1000 counts ของ ADC และให้พร้อมเกิด event ใหม่หลังค่าต่ำกว่า 900 counts ใช้ไดรเวอร์เดิม อ่านเอกสารบอร์ดเพื่อเทียบช่องตาม SDK กับป้ายบนบอร์ด งดส่ง event จนกว่าค่าอ่านจะใช้ได้ คง `pots`, `caps` และ `scan5` เพิ่มขั้นทดสอบจริงใน `tests/qwa309_io.json` ให้เห็นหนึ่ง event ต่อการข้ามเกณฑ์ และบันทึกว่าปุ่มบนบอร์ดทดสอบหมุนถึงทั้งสองเกณฑ์หรือไม่ บันทึกผล CapSense และ SCB5 แยก

[เทมเพลตและเทสต์](../.claude/skills/pse84-firmware/templates/qwa309-io/) · [เอกสารบอร์ด TESAIoT](../.claude/skills/qwa309/boards/tesaiot/README.md)

## เพิ่มคำสั่ง mailbox สำหรับ CM55

> ใช้ `dual-core-ipc` บน `kit-pse84-ai` แบบ bare metal ทั้ง CM33 และ CM55 เพิ่มคำสั่งคอนโซล `square <n>` สำหรับจำนวนเต็ม 0 ถึง 255 ให้ CM33 ดูแลคอนโซลและตรวจอินพุต ส่วน CM55 คำนวณผ่าน `ipc-mailbox` ใช้ command ID ของแอปและแสดง error เมื่อ mailbox timeout เพิ่มกรณีค่าถูกต้องและค่านอกช่วงใน `tests/dual_core_ipc.json` โดยคงการตรวจ ping และ LED ที่ควบคุมโดย CM55

[เทมเพลตและเทสต์](../.claude/skills/pse84-firmware/templates/dual-core-ipc/)

## เปลี่ยนคาบของ task ใน FreeRTOS

> ใช้ `rtos-dual` บน `tesaiot` แบบ FreeRTOS ทั้งสองคอร์ เพิ่ม `blink period <ms>` เพื่อกำหนดคาบของ task LED บน CM33 จาก 100 ถึง 2000 ms และคงคำสั่ง `blink` สำหรับอ่านสถานะ ส่งค่าให้ task ด้วยกลไกที่เหมาะกับ FreeRTOS ให้ mailbox worker อยู่บน CM55 ตามเดิม เพิ่มการตรวจคาบใหม่ การปฏิเสธค่าผิด และการตอบ `ping` กับ `uptime` หลังเปลี่ยนค่าใน `tests/rtos_dual.json`

[เทมเพลตและเทสต์](../.claude/skills/pse84-firmware/templates/rtos-dual/)

## ต่อเติมหน้าจอ LVGL ที่สร้างจากสเปก

> ใช้ `lvgl-ui-app` บน `tesaiot` กับจอ Waveshare DSI ที่รองรับ แบบ bare metal ทั้งสองคอร์และ `ipc-mailbox` ใน `ui/ui.json` ให้เพิ่ม label หน้าจอที่สองโดยผูกกับ `level` เดิม วางภายในจอ สร้างไฟล์ C และ `tests/ui_app.json` ใหม่ ใช้คำสั่ง UART `uiset` และ `uitree` จาก CM33 ตรวจว่าหน้าจอที่ CM55 ใช้ได้รับค่าที่เปลี่ยน ทดสอบการเปลี่ยนหน้าจอและ slider ด้วยการสัมผัสจอจริงแยกต่างหาก

[เทมเพลต](../.claude/skills/pse84-firmware/templates/lvgl-ui-app/) · [การออกแบบ UI และการสร้างเทสต์](../.claude/skills/ui-designer/SKILL.md)
