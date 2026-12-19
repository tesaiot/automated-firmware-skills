# การพัฒนาเฟิร์มแวร์ TESAIoT

[English](README.md)

[![สถาปัตยกรรมและขั้นตอนพัฒนาเฟิร์มแวร์ ชุดข้อมูลบอร์ด คอมโพเนนต์ และเทมเพลตแอปเป็นอินพุตให้เครื่องมือบนพีซีสำหรับสร้างเฟิร์มแวร์ E84 จากนั้น build อนุมัติแฟลช และทดสอบ หรือรับช่วงเขียนโค้ดใน VS Code หลังสร้างโปรเจกต์](images/firmware-architecture-workflow.png)](docs/software-architecture.th.md)

พัฒนาเฟิร์มแวร์สำหรับ Infineon PSOC Edge E84 AI Kit หรือ TESAIoT Dev Kit ด้วย Claude Code หรือ ChatGPT ไฟล์ `SKILL.md` ในรีโพซิทอรีเป็นคู่มือให้ผู้ช่วยเลือกชุดข้อมูลบอร์ด ไดรเวอร์ฮาร์ดแวร์ มิดเดิลแวร์ และแอปทดสอบ แล้วประกอบและตรวจสอบโปรเจกต์ ModusToolbox นอกจากนี้ยังเรียกสคริปต์โดยตรงจาก Git Bash ได้ [คู่มือกระบวนการพัฒนาเฟิร์มแวร์](.claude/skills/pse84-firmware/SKILL.md)

**นโยบายการ build** ใช้ BSP ของ Infineon และคอมโพเนนต์ของรีโพซิทอรีนี้ ยึดเฟิร์มแวร์ TESAIoT SDK เป็นข้อมูลอ้างอิงฮาร์ดแวร์ และใช้ซอร์สโค้ดเป็นแนวทางเขียนคอมโพเนนต์ ห้าม build SDK หรือเพิ่ม SDK เป็น build dependency ในโครงการนี้ [ข้อกำหนดของโครงการ](CLAUDE.md)

| Board ID | เลือกเมื่อ |
| --- | --- |
| `kit-pse84-ai` | ใช้ Infineon AI Kit เปล่า รวมถึง LED และเซนเซอร์บนโมดูล |
| `tesaiot` | ใช้ AI Kit บนบอร์ดฐาน QWA309 พร้อมอุปกรณ์ของบอร์ดฐาน เช่น โพเทนชิโอมิเตอร์ CapSense และ LED matrix |

**การตรวจขอบเขตบอร์ด** อุปกรณ์ QWA309 เช่น โพเทนชิโอมิเตอร์และ SW4 ของบอร์ดฐาน ต้องใช้ `tesaiot` หาก prompt ขอใช้อุปกรณ์เหล่านี้กับ `kit-pse84-ai` hook ของ Claude Code จะหยุดคำขอ การสร้างโปรเจกต์ การ build และการคอมไพล์ตรวจขอบเขตบอร์ดเช่นกัน สำหรับ prompt ที่ต้องการพูดคุยเท่านั้น ให้เพิ่ม `#board-ok` เพื่อข้ามเฉพาะ prompt hook ส่วนการตรวจเฟิร์มแวร์ยังทำงานตามปกติ [รายละเอียดการตรวจ](.claude/skills/pse84-firmware/SKILL.md#board-scope-pin-claim-and-hardware-setting-gates)

## เลือกวิธีทำงานกับผู้ช่วย

| แนวทาง | วิธีเริ่ม |
| --- | --- |
| **Claude Code** | เปิด Claude Code ใน `automated-firmware-skills/` เพื่อใช้ skills และ prompt hook ของโครงการ ระบุบอร์ด พฤติกรรมที่ต้องการ และเกณฑ์ทดสอบ [ข้อกำหนดของโครงการ](CLAUDE.md) |
| **ChatGPT** | เปิดรีโพซิทอรีเฟิร์มแวร์ใน workspace ที่ ChatGPT เข้าถึงได้ หรือส่งไฟล์ `.claude/skills/pse84-firmware/SKILL.md` พร้อมเอกสารบอร์ดและคอมโพเนนต์ที่ลิงก์ไว้สำหรับงานนั้น ขอให้ใช้สคริปต์โครงการ หาก ChatGPT รันคำสั่งบนเครื่องพัฒนาไม่ได้ ให้รันคำสั่งที่จัดเตรียมใน Git Bash บนเครื่อง [คู่มือกระบวนการพัฒนาเฟิร์มแวร์](.claude/skills/pse84-firmware/SKILL.md) |
| **ส่งต่อให้ VS Code** | ขอให้ผู้ช่วยสร้างโปรเจกต์ ModusToolbox และรวมไดรเวอร์ฮาร์ดแวร์กับมิดเดิลแวร์ที่เลือก จากนั้นรับช่วงเขียนโค้ดแอป build และดีบักเองใน workspace ของ VS Code ที่สร้างให้ [ขั้นตอนส่งต่อให้ VS Code](#ส่งต่อให้-vs-code) |

หากต้องการให้ผู้ช่วยทำงานครบขั้นตอน ผู้ช่วยสามารถเขียนโค้ดแอป build และตรวจ UART ต่อได้เมื่อเข้าถึงเครื่องมือและบอร์ด ให้อนุมัติก่อนแฟลชทุกครั้ง [ตัวอย่าง prompt](docs/firmware-prompt-examples.th.md)

## รีโพซิทอรี TESAIoT และทางเลือกการพัฒนาเฟิร์มแวร์

สมาคมสมองกลฝังตัวไทย (TESA) เผยแพร่โครงการฮาร์ดแวร์ เฟิร์มแวร์ และแพลตฟอร์มผ่านองค์กร TESAIoT บน GitHub ส่วน Git origin ของ checkout นี้คือ `tesaiot/automated-firmware-skills` ที่นำกระบวนการพัฒนาจากโครงการต้นทางมาปรับให้ใช้กับ TESAIoT Dev Kit [TESAIoT บน GitHub](https://github.com/tesaiot) · [รีโพซิทอรีกระบวนการพัฒนา](https://github.com/tesaiot/automated-firmware-skills) · [โครงการต้นทาง](https://github.com/vsupacha/automated-firmware-skills)

| แนวทาง | เหมาะกับงาน | เริ่มที่ |
| --- | --- | --- |
| **Automated Firmware Skills** | พัฒนาเฟิร์มแวร์ C แบบแยกชั้นจากชุดข้อมูลบอร์ด คอมโพเนนต์ และแอปทดสอบ ใช้ ModusToolbox กับ BSP ของ Infineon และสคริปต์สร้างโปรเจกต์ build และทดสอบ UART ในรีโพซิทอรีนี้ | [วงจรการพัฒนา](docs/development-lifecycle.th.md) |
| **TESAIoT Dev Kit Firmware Stack & SDK** | เริ่มจากเฟิร์มแวร์ Dev Kit ที่รวมฟังก์ชันไว้แล้ว เลือกเทมเพลต ModusToolbox แบบ C หรือแบบที่มี MicroPython พร้อมตัวอย่าง C เอกสาร API และไฟล์เฟิร์มแวร์สำเร็จรูป | [รีโพซิทอรี SDK](https://github.com/tesaiot/tesaiot-pse84-devkit-sdk) · [เอกสาร SDK](https://tesaiot.github.io/tesaiot-pse84-devkit-sdk/) |
| **TESAIoT Dev Kit Zephyr BSP + UI** | พัฒนาแอป BSP หรือไดรเวอร์บน Zephyr ในรุ่น **Developer Preview** ใช้ `west` และ Zephyr SDK รองรับจอ DSI ระบบสัมผัส เซนเซอร์ และ Wi-Fi ของ Dev Kit พร้อมตัวจำลอง LVGL ที่เปิดได้โดยไม่ต่อบอร์ด ตรวจสถานะฟีเจอร์ก่อนเลือกใช้ | [รีโพซิทอรี Zephyr](https://github.com/tesaiot/tesaiot-pse84-devkit-zephyr) · [สถานะฟีเจอร์](https://github.com/tesaiot/tesaiot-pse84-devkit-zephyr#status) |

เมื่อต้องการพัฒนาด้วย SDK หรือ Zephyr ให้เปิด checkout ของโครงการที่เลือกและทำตามขั้นตอนติดตั้ง build และแฟลชของโครงการนั้น SDK มี `bento-firmware-template-mtb-only` สำหรับ C และ `bento-firmware-template-mtb-mpy` สำหรับ C ร่วมกับ MicroPython ส่วนในรีโพซิทอรีกระบวนการพัฒนานี้ เฟิร์มแวร์ SDK เป็นแหล่งอ้างอิงฮาร์ดแวร์ตามนโยบายการ build ข้างต้น [เทมเพลต SDK](https://github.com/tesaiot/tesaiot-pse84-devkit-sdk) · [เริ่มใช้ Zephyr](https://github.com/tesaiot/tesaiot-pse84-devkit-zephyr#quick-start)

ดูตัวอย่างเฟิร์มแวร์ middleware และแอปใน Developer Hub ดูแพลตฟอร์ม IoT สำหรับติดตั้งเองใน Community Edition และสื่อการเรียนรู้แบบเปิดด้านระบบสมองกลฝังตัวใน TESA Qualification Program [Developer Hub](https://github.com/tesaiot/developer-hub) · [Community Edition](https://github.com/tesaiot/tesaiot-community-edition) · [TESA Qualification Program](https://github.com/tesaiot/tesa-qualification-program)

## เตรียมเครื่องพัฒนา

1. ใช้ Git for Windows (Git Bash), Python 3.10 ขึ้นไปพร้อม `pyserial`, ModusToolbox 3.9 พร้อม Project Creator และ Device Configurator, Programming Tools, Arm GNU GCC และ Edge Protect Security Suite หากต้องการรับช่วงใน VS Code ให้ติดตั้ง VS Code และส่วนขยาย `infineonag.modustoolbox-for-vscode` [รุ่นเครื่องมือและการตั้ง path](.claude/skills/pse84-firmware/reference/tools.md)
2. ใช้ path ที่เป็น ASCII สำหรับรีโพซิทอรี app workspace และ ModusToolbox โดยไม่มีช่องว่างหรืออักษรไทย กำหนด `PSE84_WS` ใน shell หรือ `pse84.local.env` ที่ Git ไม่ติดตาม ควรเก็บ app workspace นอก Dropbox หาก build ในโฟลเดอร์ที่ซิงก์ ให้รอ Dropbox ซิงก์เสร็จ พักระหว่าง `getlibs` และ build แล้วเปิดซิงก์อีกครั้ง ค้นหา probe และพอร์ตอนุกรมใหม่ในแต่ละเครื่อง [การตั้ง workspace](.claude/skills/pse84-firmware/scripts/env.sh)
3. เปิด Git Bash ในโฟลเดอร์รีโพซิทอรีนี้ หากผู้ช่วยเข้าถึงไฟล์ในเครื่องได้ ให้ตั้งโฟลเดอร์นี้เป็นโฟลเดอร์ทำงานของผู้ช่วยด้วย [ข้อกำหนดของโครงการ](CLAUDE.md)

โปรไฟล์บอร์ดระบุ BSP ของผู้ผลิตรุ่น 1.4.0 ในการ bring-up เดือนพฤศจิกายน 2026 Project Creator เลือก BSP 1.5.0.1211 โดยใช้ Programming Tools 2.0, GCC 14.2.1 และ Edge Protect 2.4.0 ให้ตรวจรุ่น BSP รายการ dependency และรุ่นเครื่องมือที่บันทึกในแต่ละ build [ผลตรวจเรื่องรุ่น BSP](docs/architecture-review.th.md)

วันที่ 19 พฤศจิกายน 2026 ผล UART บน TESAIoT คือ `hello-world` 9/9, `blink` 6/6 และ `push-to-light` 15/16 มีการสังเกตแยกเพื่อยืนยันว่า LED1 กะพริบ ในการทดสอบ `push-to-light` แบบกดปุ่มจริง การกด `USER_BTN1` (P7.0 ป้าย SW1 บน AI Kit ที่ทดสอบ) และ QWA309 SW4 (P17.5 ป้าย SW5 บน rev1) ไม่เกิด `EVT` ประเด็นนี้ยังเปิดอยู่ [บันทึกการทดสอบบอร์ด](.claude/skills/qwa309/boards/tesaiot/README.md#verification-log)

## Lifecycle UI

Lifecycle UI คือหน้าเว็บบนเครื่องที่ใช้ Streamlit สำหรับวางแผนเฟิร์มแวร์ เรียกสคริปต์ build และทดสอบของโครงการ และเก็บหลักฐาน รันคำสั่งต่อไปนี้ใน Git Bash จากโฟลเดอร์รีโพซิทอรีเฟิร์มแวร์ ติดตั้ง dependencies ครั้งเดียวต่อ Python environment

```bash
cd .claude/skills/lifecycle-ui
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py --server.port 8501
```

| หน้า | ใช้ทำอะไร |
| --- | --- |
| [Requirement](http://127.0.0.1:8501/) | บันทึก user stories เกณฑ์ยอมรับที่วัดผลได้ และแผนทดสอบผ่าน UART หรือบนบอร์ดจริง ตรวจทานเทียบกับ snapshot ของบอร์ด เทมเพลต และคอมโพเนนต์ที่มี แล้วส่งออก `requirements-rNNN.zip` ให้ขั้นออกแบบ หน้านี้ใช้ภาษาไทย รองรับทั้งการกรอกเองและข้อเสนอจากผู้ช่วยผ่านเซสชัน Claude Code |
| [Auto](http://127.0.0.1:8501/Auto) | เลือกบอร์ด เทมเพลต ขอบเขตคอร์ และรูปแบบการทำงาน ติดตาม log สดของแต่ละขั้นตั้งแต่ตรวจเครื่องมือและขอบเขตบอร์ด สร้างโปรเจกต์ build ค้นหาบอร์ด แฟลช และทดสอบ UART ขั้นแฟลชจะรอการอนุมัติแบบใช้ครั้งเดียว โดยผูกกับบอร์ดและแฮช combined HEX ที่เลือก บันทึกผลที่สังเกตบนบอร์ดจริงแยกจากผล UART แล้วส่งออกชุดหลักฐานพร้อมบันทึกการรัน log, build manifest และข้อกำหนดทดสอบ |
| [IDE](http://127.0.0.1:8501/IDE) | ตรวจเครื่องมือ สร้างโปรเจกต์จากเทมเพลตที่เลือกพร้อมไดรเวอร์และมิดเดิลแวร์ แล้วเปิด workspace ใน VS Code เพื่อรับช่วงเขียนโค้ดแอป build และดีบักเอง |

เซิร์ฟเวอร์รับการเชื่อมต่อบน localhost เก็บข้อกำหนดและผลการรันใน `~/.pse84-lifecycle` หรือ path ที่ตั้งผ่าน `PSE84_LC_DATA` ส่วนแอปที่สร้างใช้ workspace ปกติตาม `PSE84_WS` หากต้องเลือกคอมโพเนนต์เพิ่มเติมหรือกำหนดค่าของคอมโพเนนต์ ให้ใช้ project wizard [กระบวนการ Lifecycle UI](.claude/skills/lifecycle-ui/SKILL.md) · [Project wizard](.claude/skills/web-wizard/SKILL.md)

การทดสอบ clean-room รอบแรกยืนยันการส่งออกข้อกำหนดและการตรวจเครื่องมือกับขอบเขตบอร์ด Project Creator หยุดที่ขั้นสร้างโปรเจกต์ใน Windows Temp จึงยังไม่ได้ยืนยันขั้นตอน Auto จนครบทั้ง build แฟลช และทดสอบบนบอร์ด [รายงาน clean-room](.claude/skills/cleanroom-test/reports/2026-12-19-lifecycle-ui.md)

### ภาพหน้าจอ Lifecycle UI

![หน้า Requirement แสดงตัวอย่าง story ของ LED1 และเกณฑ์ยอมรับ](images/lifecycle-ui/lifecycle-requirement.png)

**Requirement** — ตรวจทาน story ของเฟิร์มแวร์ กำหนดสิ่งที่ต้องตรวจจาก UART หรือบอร์ดจริง แล้วส่งออกข้อกำหนดที่ตรวจทานแล้วให้ขั้นออกแบบ

![หน้า Auto แสดงงาน Blink ที่รอรัน พร้อมขั้น build แฟลช และทดสอบ](images/lifecycle-ui/lifecycle-auto.png)

**Auto** — เลือกบอร์ด เทมเพลต และรูปแบบการทำงานของคอร์ แล้วรันขั้น build และทดสอบ ติดตาม log สด อนุมัติอิมเมจที่เลือกก่อนแฟลช และรวบรวมหลักฐานการรัน

![หน้า IDE แสดงขั้นตรวจเครื่องมือ สร้างโปรเจกต์ และเปิด IDE ที่รอรัน](images/lifecycle-ui/lifecycle-ide.png)

**IDE** — ตั้งต้นโปรเจกต์พร้อมไดรเวอร์และมิดเดิลแวร์ของเทมเพลต แล้วเปิด workspace ใน VS Code เพื่อรับช่วงพัฒนาแอปเอง

## สร้างแอปแรก

ตัวอย่าง Git Bash นี้ใช้ `C:/pse84-ws/apps` ที่เขียนได้ เปลี่ยน workspace และ Board ID ให้ตรงกับเครื่องและบอร์ดของคุณ ขั้นตอนสร้างโปรเจกต์และ build ทำได้ก่อนต่อบอร์ด

```bash
FW=.claude/skills/pse84-firmware/scripts
export PSE84_WS=C:/pse84-ws/apps
BOARD=kit-pse84-ai
APP="$PSE84_WS/hello-dev"

bash "$FW/check_tools.sh" "$BOARD" &&
  bash "$FW/new_app.sh" "$BOARD" hello-dev "$PSE84_WS" hello-world \
    --scope cm33 --model cm33=baremetal &&
  bash "$FW/build.sh" "$APP"
```

เมื่อผ่านจะเห็น `Created ...` และ `BUILD: PASS` พร้อม `build/app_combined.hex` และ `build/manifest.txt` ในโฟลเดอร์แอป [การสร้างโปรเจกต์และการตั้งค่า BSP](.claude/skills/pse84-firmware/reference/project.md)

## ส่งต่อให้ VS Code

เลือกบอร์ด เทมเพลต โหมดการทำงานของแต่ละคอร์ และไดรเวอร์กับมิดเดิลแวร์ที่เข้ากัน ผู้ช่วยใช้ `new_app.sh` ตั้งต้นโปรเจกต์และเพิ่มคอมโพเนนต์ที่เข้ากันผ่าน `--components` เมื่อต้องการ เมื่อเห็น `Created ...` ให้รัน `bash "$FW/open_ide.sh" "$APP"` เพื่อเปิดไฟล์ `.code-workspace` ที่สร้าง แล้วเขียนโค้ดแอป build และดีบักเองใน VS Code เมื่อต้องใช้ build manifest ของโครงการ ให้รัน `build.sh` และใช้สคริปต์แฟลชด้านล่างเพื่อตรวจ manifest และตัวตนบอร์ด [สคริปต์ส่งต่อให้ VS Code](.claude/skills/pse84-firmware/scripts/open_ide.sh) · [ตัวอย่าง prompt สำหรับตั้งต้นโปรเจกต์](docs/firmware-prompt-examples.th.md)

## รันบนบอร์ด

1. ต่อ **USB-C J1 สำหรับดีบัก** ของ AI Kit รัน `bash "$FW/discover.sh" "$BOARD"` ตรวจ `IDENTITY: PASS` และข้อมูล bench ที่บันทึก หากมีหลาย probe ให้เลือกด้วย `--serial`
2. สำรองเฟิร์มแวร์เดิมที่ต้องใช้กู้คืน เมื่ออนุมัติให้แฟลชอิมเมจลงบอร์ดที่ระบุแล้ว ให้รัน `bash "$FW/flash.sh" "$APP" --yes` รอ `FLASH: PASS` และทำตาม `ACTION: POWER_CYCLE` หากปรากฏ สคริปต์ตรวจ build manifest และตัวตนบอร์ดก่อนแฟลช [การแฟลชและกู้คืน](.claude/skills/pse84-firmware/reference/build-flash-test.md)
3. ปิด serial monitor และ dashboard ที่จับพอร์ต จากนั้นรันการทดสอบ UART จาก shell เดิม ควรเห็น `READY` และผลผ่าน

```bash
python "$FW/serial_test.py" auto "$APP/tests/hello_world.json" \
  "$APP/logs/test-hello-world.log" --board "$BOARD" --wait-port 60
```

ทดสอบต่อด้วย `blink` เพื่อตรวจ LED1 และ `push-to-light` เพื่อตรวจคำสั่งคอนโซลและปุ่มจริง เทมเพลตแต่ละตัวกำหนดคอร์ โหมดการทำงาน อุปกรณ์ และไฟล์ทดสอบของตนเอง [ตารางเทมเพลต](docs/firmware-reference.th.md)

## ตัวอย่าง prompt สำหรับต่อยอด blink

> เริ่มจาก `blink` บน `kit-pse84-ai` แบบ CM33 bare metal คงค่าเริ่มต้น 500 ms และเพิ่มคำสั่ง UART `period <ms>` ที่รับจำนวนเต็ม 100 ถึง 2000 ให้ `info` แสดงค่าปัจจุบัน เมื่ออินพุตไม่ถูกต้องให้แจ้งข้อผิดพลาดและคงค่าเดิม เพิ่มกรณีทดสอบใน `tests/blink.json` สำหรับค่าเริ่มต้น การเปลี่ยนค่าที่ถูกต้อง การปฏิเสธค่าที่ผิด และการส่ง `BLINK` ต่อเนื่อง เมื่อมีบอร์ด ให้สังเกต LED1 ที่อัตราใหม่และบันทึกแยกจากผล UART

ดู prompt เพิ่มเติมสำหรับปุ่ม เซนเซอร์ QWA309 งานสองคอร์ และ LVGL [firmware-prompt-examples.th.md](docs/firmware-prompt-examples.th.md)

## พัฒนาและดูแลเฟิร์มแวร์

| งาน | เอกสาร |
| --- | --- |
| ขอให้ผู้ช่วยต่อยอดแอปทดสอบ | [ตัวอย่าง prompt](docs/firmware-prompt-examples.th.md) |
| วางแผน แก้ไข ตรวจทาน และส่งมอบ | [วงจรการพัฒนา](docs/development-lifecycle.th.md) · [Lifecycle UI](#lifecycle-ui) |
| หาแหล่งข้อมูลฮาร์ดแวร์ เลือกไดรเวอร์ และติดตามข้อมูลถึง UART | [คู่มือจากฮาร์ดแวร์ถึงแอป](docs/firmware-reference.th.md) · [นโยบายแหล่งข้อมูลฮาร์ดแวร์](docs/hardware/README.th.md) |
| ทำความเข้าใจกระบวนการ build คอร์ และ IPC | [สถาปัตยกรรมซอฟต์แวร์](docs/software-architecture.th.md) · [ผลทบทวนสถาปัตยกรรม](docs/architecture-review.th.md) |
| ค้นหาหรือเพิ่มคอมโพเนนต์ | [บัญชีคอมโพเนนต์](docs/components.th.md) · [โครงสร้าง manifest](.claude/skills/pse84-firmware/reference/components.md) |
| แก้ปัญหาฮาร์ดแวร์ UART เซนเซอร์ หรือจอ | [การแก้ปัญหา](.claude/skills/pse84-firmware/reference/troubleshooting.md) · [เครื่องมือดีบักเซนเซอร์](.claude/skills/sensor-debug/SKILL.md) · [เครื่องมือออกแบบ UI](.claude/skills/ui-designer/SKILL.md) |
| ดูข้อจำกัดและงานถัดไป | [รายการงานค้าง](docs/jobs-to-be-done.th.md) |

เก็บการแก้ไขที่จะใช้ซ้ำไว้ในชุดข้อมูลบอร์ด คอมโพเนนต์ หรือเทมเพลต ส่วนโปรเจกต์ที่สร้าง ผล build ข้อมูล bench ไฟล์สำรองแฟลช และค่าตั้งเครื่องอยู่ใน workspace

## ฮาร์ดแวร์

ดูขา ชื่อชิ้นส่วน บัส และการต่อสายจากเอกสารบอร์ด รวมถึงผลของกล้องและสวิตช์ต่อ SCB5 [เอกสาร AI Kit](.claude/skills/psoc-e84-ai-kit/boards/kit-pse84-ai/README.md) · [เอกสาร TESAIoT](.claude/skills/qwa309/boards/tesaiot/README.md)

**ข้อควรระวังเกี่ยวกับภาพผังขา rev1** ภาพใน `images/` ระบุขาของโพเทนชิโอมิเตอร์ D0–D9 ปุ่ม และ A0–A5 ผิด ให้ใช้เอกสารบอร์ดสำหรับการต่อสายและการเขียนเฟิร์มแวร์ [ภาพผังขา rev1](images/TESAIoT%20Dev%20Kit%20rev1%20pinout.jpg) · [ผลตรวจเทียบรายขา](docs/hardware/tesaiot-pinout-crosscheck.th.md)

## เครดิตและสัญญาอนุญาต

- กระบวนการพัฒนานี้ต่อยอดจากโครงการต้นทางภายใต้ MIT [automated-firmware-skills](https://github.com/vsupacha/automated-firmware-skills)
- E84_TouchUI ของทีม TESA ในโครงการ WheelSense ภายใต้ MIT เป็นแนวทางสำหรับการแพตช์ไลบรารีบน Windows การลองที่อยู่สำรองของ BMM350 ข้อมูล JSON Lines ใน `sensor-debug` และบันทึกการแก้ปัญหา [E84_TouchUI](https://github.com/NnopponS/WheelSense_Project/tree/prototype/tesaIoT-hackathon/firmware/E84_TouchUI)
- เฟิร์มแวร์ TESAIoT Dev Kit SDK เป็นแหล่งอ้างอิงขา บัส ที่อยู่ และชื่อชิ้นส่วน [TESAIoT SDK](https://github.com/tesaiot/tesaiot-pse84-devkit-sdk)
- Infineon จัดทำ BSP โค้ดตัวอย่าง และไลบรารีไดรเวอร์ ดูแหล่งที่มาใน manifest ของคอมโพเนนต์ ไฟล์จากผู้ผลิตใช้สัญญาอนุญาตของตนเอง [BSP ของ Infineon](https://github.com/Infineon/TARGET_KIT_PSE84_AI)
