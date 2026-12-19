# สถาปัตยกรรมซอฟต์แวร์ TESAIoT

[English](software-architecture.md)

รีโพซิทอรีนี้สร้างและตรวจเฟิร์มแวร์สำหรับ Infineon PSOC Edge E84 AI Kit และ TESAIoT Dev Kit ที่เพิ่มบอร์ดฐาน QWA309 Claude Code หรือ ChatGPT ใช้ไฟล์ `SKILL.md` ของรีโพซิทอรีเป็นคู่มือเลือกและประกอบคอมโพเนนต์เป็นโปรเจกต์ ModusToolbox สำหรับ E84 การ build ใช้ BSP ของ Infineon และคอมโพเนนต์ของโครงการ ส่วนเฟิร์มแวร์ TESAIoT SDK กำหนดชื่อและการแมปฮาร์ดแวร์ ใช้ซอร์ส SDK เป็นแนวทางเขียนโค้ดและไม่นำ SDK มา build ในโครงการนี้ [คู่มือกระบวนการพัฒนาเฟิร์มแวร์](../.claude/skills/pse84-firmware/SKILL.md) · [ข้อกำหนดโครงการ](../CLAUDE.md)

## ขอบเขตระบบ

```mermaid
flowchart TB
    developer["Claude Code หรือ ChatGPT"] --> engine["สคริปต์ Bash และ Python"]
    skill["คำแนะนำใน SKILL.md"] --> developer
    wizard["ตัวช่วยเลือกโปรเจกต์"] --> engine
    inputs["ข้อมูลบอร์ดและเทมเพลต C"] --> engine
    engine --> project["โปรเจกต์ ModusToolbox ที่สร้างแล้ว"]
    vendor["เครื่องมือ BSP และไลบรารี Infineon"] --> project
    project --> ide["ส่งต่อให้นักพัฒนาใน VS Code"]
    project --> image["Combined HEX พร้อม secure image ที่ลงนาม"]
    image -->|แฟลชผ่าน KitProg3| target["เฟิร์มแวร์ E84"]
    target -->|คำสั่งและผล UART| host["เทสต์อนุกรมและเครื่องมือเซนเซอร์"]
```

| ส่วน | หน้าที่ | จุดเริ่มต้น |
| --- | --- | --- |
| กระบวนการบนพีซี | เลือกค่า สร้างซอร์ส build แฟลช และทดสอบ Bash เรียกเครื่องมือ ส่วน Python อ่าน manifest ตรวจความเข้ากันได้ และทดสอบ UART | [สคริปต์](../.claude/skills/pse84-firmware/scripts/) |
| ชุดข้อมูลฮาร์ดแวร์ | ระบุโปรไฟล์และชิ้นส่วน จัดเตรียม C API การจองทรัพยากร สวิตช์ และหลักฐาน | [AI Kit](../.claude/skills/psoc-e84-ai-kit/) · [QWA309](../.claude/skills/qwa309/) |
| เฟิร์มแวร์ที่ใช้ซ้ำ | รองรับบอร์ด รูปแบบการทำงาน IPC และบริการ | [บัญชีคอมโพเนนต์](components.th.md) · [Manifest](../.claude/skills/pse84-firmware/reference/components.md) |
| เทมเพลตแอป | จุดเริ่มต้น C ของแต่ละตัวเลือก รายการคอมโพเนนต์ hook และ UART spec | [เทมเพลต](../.claude/skills/pse84-firmware/templates/) |
| เครื่องมือในเครื่อง | ตัวช่วยเลือกโปรเจกต์ เครื่องมือตรวจเซนเซอร์ทาง UART และเครื่องมือออกแบบจอ LVGL | [Wizard](../.claude/skills/web-wizard/SKILL.md) · [เซนเซอร์](../.claude/skills/sensor-debug/SKILL.md) · [UI](../.claude/skills/ui-designer/SKILL.md) |

ซอร์สของ workflow อยู่ใน `.claude/skills/` ส่วนแอปที่สร้าง `mtb_shared` cache และทะเบียน bench อยู่ใน `PSE84_WS` ซึ่งเริ่มต้นเป็น `apps/` ตั้ง workspace และเครื่องมือเครื่องนั้นใน `pse84.local.env` โปรไฟล์บอร์ดอธิบายชนิดบอร์ด ส่วนทะเบียน bench ระบุ probe และพอร์ต UART ในเครื่อง [การตั้ง environment](../.claude/skills/pse84-firmware/scripts/env.sh) · [การค้นหาโปรไฟล์ด้วย Python](../.claude/skills/pse84-firmware/scripts/packs.py) · [Git ignore](../.gitignore)

## ชั้นของเฟิร์มแวร์

| ชั้น | หน้าที่ | ตัวอย่าง |
| --- | --- | --- |
| แอป | เชื่อมคอมโพเนนต์ใน `main.c` ของแต่ละคอร์ กำหนดคำสั่งคอนโซลและเทสต์ | `push-to-light`, `sensors`, `rtos-dual`, `lvgl-ui-app` |
| บริการ | ให้บริการใช้ซ้ำเหนือ API บอร์ด | คอนโซล debounce ปุ่ม ควบคุม LED และ LVGL |
| การทำงาน | เลือกคอร์ โมเดลต่อคอร์ และโปรโตคอลระหว่างคอร์ | Bare-metal loop, FreeRTOS, shared-memory mailbox |
| การรองรับบอร์ด | เชื่อม API กับ BSP alias การตั้งค่าที่ generate และไดรเวอร์ผู้ผลิต | UART, GPIO, เซนเซอร์, จอและสัมผัส, QWA309 I/O |

แอปเรียก API ของบริการ จุดเริ่มต้น และ IPC ตามที่ใช้ ให้จัดการขาและ peripheral ระดับล่างในชั้นบอร์ด เมื่อเปลี่ยนการตั้ง BSP ให้แก้ `design.modus` หรือ overlay แล้วสร้างไฟล์ตั้งต้นใหม่ [การแบ่งชั้น](../.claude/skills/pse84-firmware/reference/layering.md)

`packs.py` อ่าน `pack.json` จากโฟลเดอร์ข้างเคียง โปรไฟล์ `tesaiot` สืบทอดจาก `kit-pse84-ai` และเพิ่มกลุ่ม QWA309 กับคอมโพเนนต์เริ่มต้น `qwa309-board` แต่ละคอมโพเนนต์มี manifest และอาจมีไฟล์ตามผังโปรเจกต์ที่สร้าง ตัว resolver ขยาย dependency และค่าประจำบอร์ด ตรวจตัวเลือกที่เข้ากัน แล้วคัดลอกไฟล์และเพิ่ม dependency กับค่า Makefile ส่วน `scopes.txt` ระบุว่าเทมเพลตมีซอร์สแอปสำหรับคอร์และรูปแบบการทำงานใด [โปรไฟล์ AI Kit](../.claude/skills/psoc-e84-ai-kit/boards/kit-pse84-ai/board.env) · [โปรไฟล์ TESAIoT](../.claude/skills/qwa309/boards/tesaiot/board.env) · [Resolver](../.claude/skills/pse84-firmware/scripts/components.py)

## บทบาทคอร์และ IPC

| Scope | CM33 Secure | CM33 Non-secure | CM55 | เทมเพลต |
| --- | --- | --- | --- | --- |
| `cm33` | เริ่มระบบตาม BSP | ตั้งบอร์ด UART และ app loop | พัก | เจ็ดเทมเพลตเป็น bare metal รวม bring-up และเซนเซอร์ |
| `dual` | เริ่มระบบตาม BSP | ตั้งบอร์ด เริ่ม CM55 และดูแลแอปฝั่ง UART | Worker และ peripheral ที่รับผิดชอบ รวมงานกราฟิกเมื่อเลือกใช้ | `dual-core-ipc`, `lvgl-demo`, `lvgl-ui-app` เป็น bare metal ทั้งสองคอร์ ส่วน `rtos-dual` ใช้ FreeRTOS ทั้งคู่ |
| `cm55` | เริ่มระบบตาม BSP | วางแผนให้เริ่ม CM55 | วางแผนให้รันคอนโซลและแอป | Manifest มีสถานะ planned เทมเพลตแอปปัจจุบันใช้สอง scope แรก |

ในเทมเพลตสองคอร์ที่มีอยู่ CM33 ตั้ง mailbox ก่อนเปิด CM55 จากนั้น CM55 ประกาศความพร้อมและ polling เลขลำดับ CM33 เขียนคำสั่งและอาร์กิวเมนต์ก่อนเลขลำดับ ส่วน CM55 เขียนสถานะและผลก่อนตอบรับเลขลำดับ การสื่อสารใช้ 256 ไบต์ท้ายช่วง SoCMEM ร่วมของ BSP การแมปแบบ non-cacheable บน CM55 และ memory barrier BSP ยังถือครองช่องและ interrupt ของ IPC ที่ใช้เอง คอนโซลจำกัดเวลารอและแจ้ง timeout ส่วน FreeRTOS ใช้ scheduler แยกแต่ละคอร์ [สัญญา mailbox](../.claude/skills/pse84-firmware/exec_templates/ipc-mailbox/files/shared/ipc_mailbox.h) · [Bare-metal worker](../.claude/skills/pse84-firmware/templates/dual-core-ipc/proj_cm55/main.c) · [FreeRTOS worker](../.claude/skills/pse84-firmware/templates/rtos-dual/proj_cm55/main.c) · [Scope CM55](../.claude/skills/pse84-firmware/exec_templates/scope-cm55/component.json)

```mermaid
sequenceDiagram
    participant PC as เทสต์ UART บนพีซี
    participant M33 as คอนโซล CM33_NS
    participant Mailbox as Mailbox ร่วม
    participant M55 as Worker CM55
    M33->>Mailbox: ตั้งต้น mailbox
    M33->>M55: เริ่มคอร์
    M55->>Mailbox: ส่งสถานะพร้อมและ heartbeat
    PC->>M33: ส่ง ping หรือคำสั่งแอป
    M33->>Mailbox: เขียนคำสั่งแล้วเขียนเลขลำดับ
    M55->>Mailbox: อ่านคำสั่ง เขียนผล แล้วตอบรับเลขลำดับ
    M33->>Mailbox: อ่านสถานะและผลที่ตอบรับแล้ว
    M33-->>PC: ส่งคำตอบทาง UART
```

ให้ peripheral มีคอร์เจ้าของหนึ่งคอร์ เช่น แอปจอใช้ไดรเวอร์ SCB5 รุ่น CM55 สำหรับจอและ touch เมื่อต่อ LED matrix ให้เลือกรุ่น CM55 ที่ใช้บัสเจ้าของเดียวกัน ตัว resolver ตรวจการจองซ้ำ และต้องตั้งสวิตช์กับการต่อจริงตามเอกสารบอร์ด [SCB5 รุ่น CM55](../.claude/skills/psoc-e84-ai-kit/bsp_templates/i2c-scb5-cm55/component.json) · [LED matrix รุ่น CM55](../.claude/skills/qwa309/bsp_templates/qwa309-led-matrix-cm55/component.json) · [เอกสารบอร์ด TESAIoT](../.claude/skills/qwa309/boards/tesaiot/README.md)

## จากการเลือกค่าถึงหลักฐานบนบอร์ด

| ขั้น | การตรวจและผลลัพธ์ |
| --- | --- |
| เลือกและตรวจ | Claude Code prompt hook ตรวจการระบุบอร์ดเมื่อเปิดใช้งาน ขั้นสร้างแอปตรวจชิ้นส่วน variant, dependency, โมเดลคอร์ ทรัพยากร และตัวเลือก ส่วนข้อความตั้งฮาร์ดแวร์ให้ผู้ใช้ตรวจบนบอร์ด |
| สร้าง | `new_app.sh` เรียก Project Creator ใช้แอปต้นทางที่ตรึง revision และ vendor BSP ตรวจรุ่นกับแฮช design ตั้ง overlay และ generate BSP ตามต้องการ ใส่ board define ประกอบไฟล์ และเขียน `pse84-app.env` ขั้นนี้และ build ทำได้โดยไม่ต่อบอร์ด โหมดตัวอย่างผู้ผลิตใช้โค้ดแอปของตัวอย่าง |
| Build | `build.sh` ดึงไลบรารีตามต้องการ ตรวจการอ้างชิ้นส่วนนอกขอบเขต แพตช์ไลบรารีตาม manifest และสร้าง combined HEX ที่รวม secure image ซึ่งลงนามแล้ว เมื่อผ่านจะบันทึกอินพุต dependency ที่รายงาน และแฮชใน `build/manifest.txt` ปกติ warning ทำให้ build gate ไม่ผ่าน ใช้ `--allow-warnings` เมื่อต้องการอนุญาตให้ผ่านโดยยังมี warning |
| แฟลช | `discover.sh` บันทึก probe และพอร์ต สคริปต์แฟลชต้องได้รับอนุมัติ ตรวจความตรงกันของแอปกับบอร์ด อิมเมจกับ manifest ตัวตนและ lifecycle แล้วแฟลชและ verify มีเส้นทางระบุอิมเมจกู้คืนแยก |
| ทดสอบ | `serial_test.py` รอ `READY` ตรวจบอร์ดจาก `INFO` และรันขั้นจาก JSON คำตอบใช้ `OK`, `ERR`, `EVT` และบรรทัดที่มี tag การสังเกต LED หรือกดปุ่มจริงบันทึกแยก |

[ตรวจบอร์ด](../.claude/skills/pse84-firmware/scripts/board_gate.py) · [สร้าง](../.claude/skills/pse84-firmware/scripts/new_app.sh) · [Build](../.claude/skills/pse84-firmware/scripts/build.sh) · [ค้นหา](../.claude/skills/pse84-firmware/scripts/discover.sh) · [แฟลช](../.claude/skills/pse84-firmware/scripts/flash.sh) · [เทสต์](../.claude/skills/pse84-firmware/scripts/serial_test.py)

หากขอเพียงตั้งต้นโปรเจกต์ ผู้ช่วยหยุดที่โปรเจกต์ที่สร้างพร้อมไดรเวอร์และมิดเดิลแวร์ที่เลือก ใช้ `open_ide.sh` เปิดโปรเจกต์ใน VS Code เพื่อรับช่วงเขียนโค้ดแอป build และดีบัก คำสั่ง Program ใน IDE ใช้ขั้นตอนของ IDE หากต้องการ build manifest และการตรวจตัวตนบอร์ดของ workflow ให้ใช้ `build.sh` และ `flash.sh` [การส่งต่อให้ VS Code](../README.th.md) · [สคริปต์เปิด IDE](../.claude/skills/pse84-firmware/scripts/open_ide.sh)

## เครื่องมือเบราว์เซอร์และโค้ดบนบอร์ด

- **Project wizard** รันบนพีซี ตรวจคอมโพเนนต์ที่เลือก แล้วส่งค่าที่ผู้ใช้เลือกกลับไปให้สคริปต์จัดการต่อ [Wizard](../.claude/skills/web-wizard/SKILL.md)
- **เครื่องมือเซนเซอร์** ส่งคำสั่งผ่าน debug UART ส่วน dashboard บันทึกบรรทัดดิบและแสดงบนเบราว์เซอร์ โดยจับพอร์ตอนุกรมขณะเชื่อมต่อ [Sensor debug](../.claude/skills/sensor-debug/SKILL.md)
- **UI designer** แก้ `ui/ui.json` บนพีซี จากนั้น `ui_gen.py` สร้าง LVGL C ที่รันบน CM55, UI ID ร่วม และ UART spec ส่วน handler ของนักพัฒนาอยู่ใน `ui_actions.c` CM33 เรียกงาน UI บน CM55 ผ่าน mailbox หน้าจอเบราว์เซอร์ใช้ประมาณผลการวาด ให้ตรวจผลจากอุปกรณ์และการสังเกตจริงแยก [UI designer](../.claude/skills/ui-designer/SKILL.md) · [เทมเพลต LVGL](../.claude/skills/pse84-firmware/templates/lvgl-ui-app/)

อ่าน [คู่มือจากฮาร์ดแวร์ถึงแอป](firmware-reference.th.md) สำหรับเส้นทางข้อมูล QWA309 และตารางเทมเพลต ใช้ [วงจรการพัฒนา](development-lifecycle.th.md) สำหรับวางแผนถึงส่งมอบ และดู [ผลทบทวน](architecture-review.th.md) สำหรับหลักฐานและข้อค้นพบของ snapshot ที่ตรวจ
