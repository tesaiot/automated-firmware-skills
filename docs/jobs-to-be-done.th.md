# รายการงานค้างของเฟิร์มแวร์

[English](jobs-to-be-done.md)

เป้าหมายคือให้นักพัฒนาที่ใช้ TESAIoT Dev Kit หรือ KIT_PSE84_AI เปล่าใช้ไฟล์ `SKILL.md` ของโครงการกับ Claude Code หรือ ChatGPT ผู้ช่วยสามารถพัฒนา build และตรวจฟีเจอร์บนบอร์ด หรือตั้งต้นโปรเจกต์พร้อมไดรเวอร์และมิดเดิลแวร์ที่เลือกแล้วส่งต่อให้ VS Code ใช้เอกสารบอร์ดและเฟิร์มแวร์ SDK อ้างอิงการแมปฮาร์ดแวร์

## งานที่ทำแล้ว

- 10 ตุลาคม 2026 ทำ bring-up ของ hello-world, blink และ push-to-light บน TESAIoT ด้วย build, flash และ test พร้อมสร้าง workspace ของ VS Code [บันทึกบอร์ด](../.claude/skills/qwa309/boards/tesaiot/README.md#verification-log)
- วันเดียวกันเพิ่มตัวเลือก scope สำหรับ bare metal บน CM33 และแบบสองคอร์กับ IPC พร้อม scope gate และ option gate ของ `qspi-flash` (`flash_area` จากผลสำรวจ Infineon CE) ส่วน CM55-only อยู่ในแผน
- แอป `sensors` แบบ CM33 บน TESAIoT ยืนยัน SHT40, DPS368, BMI270 และ BMM350 ผล UART 17/17 และทดสอบ `sensor-debug` บนพีซีร่วมกับบอร์ดแล้ว

## งานบนโต๊ะทดสอบของบอร์ดฐาน

1. ตรวจข้อสงสัยเรื่อง SW5 ตาม SDK (P17.7 ป้าย SW6 บน rev1 เมื่อถอดกล้อง), สวิตช์ไฟ SW2–SW14 ตาม SDK เทียบป้าย SW1/SW2 และ DIP SW3/SW4 บน rev1, VIN และ SPI SCB หา PDF ผัง QWA309 V3_P1 ถ้าเป็นไปได้ ยืนยันแล้ว 10 ตุลาคม 2026 ว่า rev1 SW5 คือ P17.5 และ CAM OFF ดึง P17.5/P17.7 ต่ำ ส่วน CAM ON ปล่อย P17.5 เท่านั้น [ผลตรวจเทียบผังขา](hardware/tesaiot-pinout-crosscheck.th.md)
2. ทดสอบ SW5 (P17.7) เมื่อถอดกล้องและเปิด CS select ให้ `button-led` ผ่านทั้ง `USER_BTN1`, SW4 และ SW5 โดยใช้ชื่อตาม SDK ตั้งแต่ 19 ธันวาคม 2026
3. จัดทำภาพผังขา rev1 รุ่นแก้ไขจาก `boards/tesaiot/README.md` เพื่อลดข้อมูลคลาดเคลื่อนระหว่างภาพกับเอกสารบอร์ด

## การนำแนวทาง E84_TouchUI มาใช้

- [x] 10 ตุลาคม 2026 เพิ่ม `patches` ที่ใช้กับ Windows แทน BMM350 bash PREBUILD, ทางเลือกที่อยู่ BMM350, JSON Lines และ live view ใน `sensor-debug`, คู่มือแก้ปัญหา และการตรวจรุ่นเครื่องมือของ `design.modus` ใน `new_app.sh` ทดสอบ `sensors2` ผ่าน 17/17
- [x] เพิ่ม `ipc-none` สำหรับคอร์ที่ไม่แลกข้อมูล ส่วนการให้ component options เขียน Makefile keys เช่น `CY_IGNORE` และ `COMPONENTS` ยังเปิดอยู่
- [x] เพิ่ม FreeRTOS บน CM33_NS และ CM55 แยก scope กับ model ทดสอบ `rtos-dual` ผ่าน 11/11 และเพิ่มแบบฟอร์ม `web-wizard` งานค้างคือ app contract, tickless/low power, IPC semaphore และการตรวจ priority ของ IRQ [โมเดลการทำงาน](../.claude/skills/pse84-firmware/reference/exec-models.md)
- [x] ยืนยัน `display-dsi` และ `lvgl-ui` แบบ bare metal บน TESAIoT พร้อมจอ Waveshare เมื่อ 11 ตุลาคม 2026 โดย `lvgl-demo` ผ่าน UART 9/9 และ `lvgl-ui-app` ผ่าน 26/26
- [ ] ขยายการรองรับจอไปยัง FreeRTOS และตัวเลือกแผงจอ (`display_panel`) ตามแผนเดิมที่เสนอพอร์ต LVGL เพิ่ม ฟอนต์ และจุดเริ่มต้นเทมเพลต `ui_main(parent)`
- [ ] ขั้นที่ 4 คือ `radio-cyw55513` บนคอร์ที่เลือกพร้อม `wifi-mqtt` และ `ml-tflm-u55` ที่ใช้โมเดล `.incbin` และสคริปต์ตรวจ int8 [E84_TouchUI](https://github.com/NnopponS/WheelSense_Project/tree/prototype/tesaIoT-hackathon/firmware/E84_TouchUI)

## การแยกโค้ดตาม pack

- ย้ายรายการ SW4/SW5 จาก `ai-kit-board` ใน `board.c` ไปยัง `qwa309-board` ผ่าน hook ลงทะเบียนส่วนขยายบอร์ด แล้วทดสอบบนฮาร์ดแวร์อีกครั้ง
- เรื่องให้ `ai-kit-board` ใช้ `board_millis()` จาก RTOS tick เสร็จแล้ว ปัจจุบันมี `SysTick_Handler` เฉพาะเมื่อไม่มี `COMPONENT_FREERTOS` ตรวจ `components.py check` ซ้ำเมื่อ 18 ธันวาคม 2026 และมีผล `rtos-dual` 11/11 วันที่ 10 ตุลาคม [ปัญหาโมเดลการทำงานข้อ 2](../.claude/skills/pse84-firmware/reference/exec-models.md)
- ทำ pack แม่แบบสำหรับ SoM หรือบอร์ดฐานถัดไปโดยเริ่มจาก `psoc-e84-ai-kit` หรือ `qwa309` แล้วแก้ `pack.json`

## ไดรเวอร์ BSP ของ AI Kit

Header และ manifest ที่เตรียมไว้เมื่อ 10 ตุลาคม 2026 อยู่ใน `.claude/skills/psoc-e84-ai-kit/bsp_templates/` แต่ละตัวต้องมี `.c` ที่ห่อไลบรารี Infineon แอปพร้อม test spec, build โดยไม่มี warning และผลบนบอร์ด [คู่มือ BSP](../.claude/skills/psoc-e84-ai-kit/bsp_templates/README.md)

1. `i2c-scb0`, `humidity-sht4x`, `pressure-dps368`, `imu-bmi270`, `mag-bmm350` ยืนยันแล้ว 10 ตุลาคม 2026 งานต่อคือหาแหล่ง offset BMM350 ประมาณ 2.5 mT ด้วยการทดสอบ AI Kit เปล่าและทำ hard-iron calibration ตรวจ BMI270 data-ready บน INT1 (`imu_set_data_ready_cb` คืน `ERR_PARAM`) ทดสอบ BMI270 self-test ใหม่ขณะบอร์ดอยู่นิ่งหลังเคยได้ `ERR_NODEV` ตรวจว่า `bmm350_fix.bash` ยังจำเป็นกับ sensor-orientation-bmm350 v1.1 ที่ reset และทำ DAA เองหรือไม่ และรายงาน wait-loop `i < (data_timeout && retry)` ของ sensor-xensiv-dps3xx
2. ทำ `mic-pdm` และ `audio-tlv320dac3100` DAC ตอบที่ 0x18 ให้ตรวจรีจิสเตอร์ page 0 และเตรียม J8 กับลำโพง จากนั้นทำ `sensors` สองคอร์ให้ CM55 คำนวณการเอียงและความสูง
3. ทำ `psram`, `qspi-flash` (กำหนดพื้นที่ด้วย `--opt flash_area=`) และ `radar-bgt60`
4. ทำ `scope-cm55` พร้อม CM33 boot shim, `BOARD_CONSOLE_ON_CM55`, คอนโซลและ millis บน CM55 คอมโพเนนต์การทำงาน `baremetal-cm55` มีให้ใช้ในแอปสองคอร์แล้ว
5. หลัง `freertos-cm33/cm55` ทำ `radio-cyw55513`, การรองรับจอบน FreeRTOS และ `camera-usb-uvc` เมื่อมีข้อสรุปเรื่อง emUSB-Host binary EULA
6. ทำ `mic-analog` (CTB+SAR overlay และต้องจัดการการใช้ SAR ร่วมกับ `qwa309-pots`) และ `led-rgb-pwm` (เพิ่มตัวเลือก `BOARD_RGB_PWM` ใน `ai-kit-board`)

## ไดรเวอร์ QWA309

4. `qwa309-pots` ยืนยันแล้ว 10 ตุลาคม 2026 ตั้ง SAR ของ BSP ใหม่ขณะรัน งานเปิดคือหมุนสุดได้เพียง 1400–1800 counts ให้ตรวจเวลาเก็บตัวอย่างเทียบวงจรแบ่งแรงดัน
5. Header I²C SCB5 ใช้ `i2c-scb5` บน CM33_NS ในแอปคอนโซล และ `i2c-scb5-cm55` บน CM55 ในแอปจอ ไดรเวอร์บอร์ดฐานมีทั้งสองคอร์ `qwa309-led-matrix` และรุ่น `-cm55` build โดยไม่มี warning เมื่อ 18 พฤศจิกายน 2026 ให้รันบนบอร์ดที่สองซึ่ง 0x10 ตอบแล้วอัปเดตสถานะ verified ตรวจ OPTIGA ที่ 0x30 และพิจารณา `scb5-lock` เฉพาะเมื่อแอปต้องใช้ทั้งสองคอร์
6. เพิ่มการตรวจ `WHO_AM_I` หรือเทียบเท่ากับ BMI270 0x68, DPS368 0x77 และ SHT40 0x44 บน SCB0
7. ทำเทมเพลต `pot-read`, `led-matrix` และ `sensor-hub` พร้อม UART output กับ `tests/*.json` ผล clean-room 18 พฤศจิกายน 2026 พบว่ายังไม่มี `cm33 cm33_ns=freertos` สำหรับ pots + LED matrix + SW4 ให้เพิ่มตัวเลือกดังกล่าวกับเทมเพลตแรกและใช้ `scb5-lock` หากแอปต้องใช้บัสข้ามคอร์

## งานภายหลัง

8. ประสาน upstream `modus-pdl-edgitalk` ที่มี `open_ide.sh`, blink/push-to-light, exit code 10 กับ `ACTION:` และ `milestones.env` ใหม่กว่า แต่ต้องใช้ `lib/` และ `boards/` ระดับรีโพซิทอรี ตัดสินใจว่าจะนำไฟล์เข้าหรือคงชุดที่ทำงานแยก และส่งข้อมูลบอร์ดกลับ upstream รวมถึงจัดการไฟล์เกิน `skills/modus-pdl-edgitalk/scripts,\nOUT=` ใน upstream [automated-firmware-skills ต้นทาง](https://github.com/vsupacha/automated-firmware-skills)
9. เครื่องมือคือ MTB 3.9 โปรไฟล์ระบุ BSP ของผู้ผลิตรุ่น 1.4.0 ส่วน Project Creator เลือก 1.5.0.1211 ในเดือนพฤศจิกายนและแจ้ง `WARN: BSP version differs` วันที่ 19 พฤศจิกายน 2026 ผล UART บน BSP นั้นคือ `hello-world` 9/9, `blink` 6/6 และ `push-to-light` 15/16 การกด `USER_BTN1` และ SW4 จริงไม่เกิด `EVT` (บันทึกเดิมใช้ชื่อ SW1/SW5) ทดสอบเซนเซอร์ ไดรเวอร์ QWA309 และจอบน 1.5.0.1211 ก่อนปรับ `BSP_VERSION` กับ base hash ใน `boards/kit-pse84-ai/board.env` ให้ใช้เฟิร์มแวร์ TESAIoT SDK เป็นข้อมูลอ้างอิงฮาร์ดแวร์และใช้ซอร์สเป็นแนวทางเขียนโค้ด กระบวนการนี้ build ด้วย BSP ของ Infineon ส่วนการ build SDK ให้ใช้เครื่องมือและ BSP ของ SDK ใน checkout ของ SDK เอง
10. งาน CM55 + NPU ให้เริ่มจาก `mtb-example-psoc-edge-ml-*` ผ่าน `examples.sh` ส่วนแอปจอให้ทำ power cycle หลังแฟลชเมื่อ workflow ระบุ
11. ส่งการแก้ UART spec ของ `push-to-light` กลับ upstream เพราะ regex `^LED led1=1$` ล้มเหลวบนบอร์ดที่มี LED มากกว่าหนึ่งดวง
12. `lifecycle-ui`: ผูก run ในหน้า Auto กับ hand-off ของ Requirement ที่ run นั้นทำ (revision ของ baseline และ story ID ใน run record และ `EVIDENCE.md`) และให้ agent ถอนข้อเสนอที่ยังไม่รับเมื่อส่งฉบับแก้ ทดสอบ create -> build -> flash (เจ้าของกด Approve) -> UART test -> physical check จากหน้าเว็บบนบอร์ดจริง การทดสอบ clean-room วันที่ 19 ธันวาคม 2026 หยุดที่ create (Project Creator แจ้ง `winapi error 1920` ตอนลบ junction `.git` ของ BSP ใน workspace ใต้ `AppData\Local\Temp`)
