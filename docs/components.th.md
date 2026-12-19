# บัญชีคอมโพเนนต์ TESAIoT / KIT_PSE84_AI

[English](components.md)

กระบวนการนี้ประกอบคอมโพเนนต์จากชั้นล่างขึ้นมา แล้วเชื่อมในชั้นแอป `exec_templates/` และ `func_templates/` อยู่ใน `.claude/skills/pse84-firmware/` ส่วน `bsp_templates/` แยกอยู่ใน pack `psoc-e84-ai-kit` สำหรับโมดูล และ `qwa309` สำหรับบอร์ด `tesaiot`

`components.py` ตรวจ dependency รูปแบบการทำงานต่อคอร์ ชิ้นส่วนที่บอร์ดมี และการจองขาหรือ peripheral ใน `claims` ทรัพยากรมีผู้จองหนึ่งราย เว้นแต่เลือกคอมโพเนนต์ที่ประกาศ `arbitrates` สำหรับทรัพยากรนั้น `hw_settings` แสดงเป็น `ACTION: JUMPER` และแจ้งซ้ำก่อนแฟลช ดูสถานะปัจจุบันด้วย `python .claude/skills/pse84-firmware/scripts/components.py list --all` [โครงสร้าง manifest](../.claude/skills/pse84-firmware/reference/components.md) · [คู่มือจากฮาร์ดแวร์ถึงแอป](firmware-reference.th.md) · [นโยบายอ้างอิงฮาร์ดแวร์](hardware/README.th.md)

ข้อมูลวิจัย 10 ตุลาคม 2026 ใช้ dependency, Makefile และ README จาก Infineon code examples (CE) 33 โครงการ, BSP `release-v1.4.0` และ MTB manifests เฟิร์มแวร์ TESAIoT SDK เป็นข้อมูลอ้างอิงฮาร์ดแวร์ ส่วนซอร์ส SDK ใช้เป็นแนวทางเขียนโค้ดและต้องระบุที่มาเมื่อดัดแปลง กระบวนการนี้ build ด้วย BSP ของ Infineon และคอมโพเนนต์ของโครงการ หากจะ build SDK ให้ใช้ checkout ของ SDK เอง รายการ [U] ยังไม่ยืนยัน สถานะ `verified` คือทดสอบบนบอร์ดแล้ว `built` คือ build ผ่านโดยไม่มี warning และ `planned` คืออยู่ในแผนซึ่ง gate จะปฏิเสธในการประกอบทั่วไป ให้ตรวจ manifest และผลทดสอบล่าสุดของแต่ละคอมโพเนนต์ก่อนใช้

## ข้อกำหนดจากการสำรวจ

- ชุดที่ศึกษาใช้ `KIT_PSE84_AI` 1.4.0 (เครื่องมือ ≥ 3.7 และตรึง DSL 1.5.0), MTB 3.9 และ GCC 14.2.1 ตัวอย่างระบุขั้นต่ำ MTB 3.6/3.7/3.8 ตามแต่โครงการ การทดสอบกับ 3.9 ในทุก CE ยังไม่ยืนยัน [U]
- BSP มี `mtb-ipc` และ `mtb-srf` และเป็นเจ้าของ `MTB_IPC_CHAN_0`, SRF semaphore และ IRQ จึงใช้รายการจาก BSP โดยตรง รูปแบบ `.mtb` คือ `mtb://<lib>#<tag>#$$ASSET_REPO$$/<lib>/<tag>` ใช้ `latest-vN.X` หรือ tag ที่ตรึง
- แนวทางแบ่งงานคือ CM33_NS ดูแลคอนโซล การเชื่อมต่อ Wi-Fi/BT/USB ที่เก็บข้อมูล เซนเซอร์ SCB0, OPTIGA และ CAN ส่วน CM55 ดูแลกราฟิก/LVGL และ ML บน Ethos-U55 เรดาร์ หรือ PDM audio สำหรับ CM33_S ให้คง vendor boot shim จนกว่าจะนำ TF-M มาใช้
- ตามแนวทาง SDK ให้เริ่ม SAR ADC เปิด GFXSS clock และปลด XIP guard ทาง CM33 ก่อนเริ่ม CM55 มิฉะนั้น `Cy_GFXSS_Init` อาจล้มเหลว รูปแบบปกติให้ CM33 เป็นผู้ใช้ `printf`
- FreeRTOS แต่ละโปรเจกต์ใช้ `deps/freertos.mtb` ซึ่งดึง abstraction-rtos และ clib-support เพิ่ม `COMPONENTS+=FREERTOS RTOS_AWARE` และ `DEFINES+=CY_RTOS_AWARE` และมี `FreeRTOSConfig.h` ของตนเอง โดย TRUSTZONE 0, MPU 0, FPU 1, tick 1 kHz
- รายการพักไว้ ได้แก่ voice middleware ที่ใช้ LLVM/ARM, `libbento_*.a` ที่ไม่เปิดซอร์ส, โมเดล Imagimob แบบ All Rights Reserved, `audio_pdm.c` ที่สิทธิใช้งานยังไม่ชัด (ใช้ Infineon pdm-pcm เป็นแนวทาง) และ emUSB-Host ที่ต้องตัดสินใจเรื่อง binary EULA ก่อนใช้กับ `camera-usb-uvc`

## BSP และฮาร์ดแวร์

| คอมโพเนนต์ | สถานะในบัญชี | คอร์และชิ้นส่วน | API หรือแนวทาง |
| --- | --- | --- | --- |
| `ai-kit-board` | verified | CM33_NS | `board.h`, `bsp_status.h`, BSP alias |
| `qwa309-board` | built | CM33_NS, base-buttons, เพิ่มอัตโนมัติบน `tesaiot` | `qwa309.h`, SW4/SW5 ตาม SDK, `mod_qwa309_buttons.c` |
| `cm55-board` | verified | CM55 | `board55.h`, `bsp_status.h`, BSP, `rtos-dual` 11/11 และตรวจการนับเวลาใน `lvgl-demo` |
| `i2c-scb0` | verified | CM33_NS, sensors, 1.8 V | `i2c_scb0.h`, `CYBSP_I2C_CONTROLLER`, `mtb_hal_i2c_setup`, ตัวอย่าง BMI270, `sensor_i2c.c` สำหรับกู้บัส |
| `imu-bmi270` | verified | CM33_NS, sensors @0x68 | `imu_bmi270.h`, `sensor-motion-bmi270` v1, CE FreeRTOS และ `sensor_bmi270.c` |
| `humidity-sht4x` | verified | CM33_NS, sensors @0x44 | `humid_sht4x.h`, `sensor-humidity-sht4x` v1 และ `sensor_sht40.c` |
| `pressure-dps368` | verified | CM33_NS, sensors @0x77 | `baro_dps368.h`, `sensor-xensiv-dps3xx` v2, แนวทางแก้อุณหภูมิใน `sensor_dps368.c` |
| `mag-bmm350` | verified | CM33_NS, sensors @0x15 I3C | `mag_bmm350.h`, `sensor-orientation-bmm350` v1, `BMM350_I3C`, แพตช์ `bmm350.c` และ SETAASA หลัง reset |
| `radar-bgt60` | planned | CM33_NS, พิจารณา CM55 ภายหลัง | `radar_bgt60.h`, XENSIV v2, CE radar และขอบเขตรอ SPI ใน `bento_bgt60trxx_platform.c` |
| `mic-pdm` | planned | CM33_NS, IM73D122 สองตัว | `mic_pdm.h`, PDL PDM-PCM, Infineon CE pdm-pcm |
| `audio-tlv320dac3100` | planned | CM33_NS, audio @0x18, I2S TDM0 | `audio_out.h`, codec v1, CE i2s, ต้องมี J8 และลำโพง |
| `mic-analog` | planned (วิจัย) | CM33_NS, IM73A135 สองตัว | `mic_analog.h`, PDL CTB+SAR และ overlay, จอง SAR ชนกับ `qwa309-pots` |
| `qspi-flash` | planned | CM33_NS, memory | `extflash.h`, `flash_area`, PDL SMIF และ BSP memslot, CE serial-flash-readwrite, `fs-10mb` ตาม littlefs/emFile |
| `psram` | planned | CM33_NS, octal 16 MB | `psram.h`, SMIF1, CE psram-xip |
| `radio-cyw55513` | planned | CM33_NS, FreeRTOS, Wi-Fi 6 + BT 5.4 | `radio.h`, `wifi-core-freertos-lwip-mbedtls` v3, WCM, btstack, CE wifi-scan และ btstack-findme |
| `i2c-scb5` | built | CM33_NS, header/display bus 3.3 V, master | `i2c_scb5.h`, `CYBSP_I2C_CAM_CONTROLLER`, `ipc_scb5_lock.h` เป็นแนวทางกรณีใช้ร่วม |
| `i2c-scb5-cm55` | verified | CM55, SCB5 IRQ | API เดียวกัน เป็นเจ้าของบัสในแอปจอ |
| `display-dsi` | verified | CM33_NS ตั้งสัญญาณนาฬิกา, CM55 ควบคุม GFXSS และจอ Waveshare DSI 4.3 นิ้ว | `display.h`, `display-dsi-waveshare-4-3-lcd`, CE gfx-lvgl-demo, `gfxss_config.c`, `lv_port_indev.c` และ `lvgl-demo` 9/9 |
| `camera-usb-uvc` | planned (สิทธิใช้งาน) | CM55, FreeRTOS, กล้อง USB ที่ J2 | `camera_uvc.h`, emusb-host, CE ml-deepcraft-deploy-vision |
| `led-rgb-pwm` | planned (ชนทรัพยากร) | CM33_NS, leds | `rgb_pwm.h`, `CYBSP_PWM_LED_CTRL`, TCPWM0 |
| `qwa309-pots` | verified | CM33_NS, SAR ch4–7 | ตั้งค่า AutAnalog ของ BSP 1.4.0 ใหม่ขณะรัน, `cm55_sensor_poll.c`, `mod_qwa309_pots.c` |
| `qwa309-led-matrix` | built 18 พฤศจิกายน 2026, ยังไม่รันบนบอร์ด | CM33_NS, DFR0522 @0x10 | `dfr0522_rgb.c`, คำสั่ง 5 ไบต์และ shadow buffer |
| `qwa309-capsense` | built, มีผล bench บนบอร์ด raw5 | CM33_NS, PSoC 4000T @0x08 | `capsense_i2c.c`, `capsense_protocol.h` |
| `qwa309-board-cm55`, `qwa309-capsense-cm55`, `qwa309-led-matrix-cm55` | built 18 พฤศจิกายน 2026, ยังไม่รันบนบอร์ด | CM55, CapSense และ LED matrix | ใช้กับ LVGL เมื่อ CM55 ถือ SCB5 |
| `qwa309-can` | planned | CM33_NS, CAN FD0 500 kbit/s | PDL CANFD และ `modcan.c` สำหรับ bit timing |

ดู header ใน `files/` ของคอมโพเนนต์และข้อกำหนดการเรียก API [คู่มือ BSP ของ AI Kit](../.claude/skills/psoc-e84-ai-kit/bsp_templates/README.md) · [รายการใน pack](../.claude/skills/psoc-e84-ai-kit/SKILL.md)

## รูปแบบการทำงานและ IPC

| คอมโพเนนต์ | สถานะ | คอร์และพฤติกรรม |
| --- | --- | --- |
| `scope-cm33` / `scope-dual` / `scope-cm55` | verified / verified / planned | คอร์ที่รันแอปผ่าน `--scope` |
| `baremetal-cm33` | verified | CM33_NS, super-loop และ `board_millis()` จาก SysTick 1 ms |
| `freertos-cm33` | verified | CM33_NS, FreeRTOS 10.6 เป็นเจ้าของ SysTick และ `board_millis()` ใช้ kernel tick, `rtos-dual` 11/11 |
| `baremetal-cm55` | built | CM55, super-loop และ busy-wait |
| `freertos-cm55` | verified | CM55, FreeRTOS 10.6 ใช้ SysTick และปิด MVE, `rtos-dual` 11/11 |
| `ipc-none` | built | สองคอร์ทำงานแยกตามแนว E84_TouchUI |
| `ipc-mailbox` | verified | สองคอร์ใช้ส่วนท้าย `m33_m55_shared` ทดสอบบนบอร์ดครั้งแรก 10 ตุลาคม 2026 ด้วย `rtos-dual` |
| `ipc-pipes` | planned | สองคอร์, PDL `Cy_IPC_Pipe`, CE ipc-pipes และ `ipc_communication.*` สำหรับตั้ง semaphore ครั้งเดียว |
| `mtb-ipc-queue` | planned | สองคอร์ใช้คิว RTOS บนช่องนอกช่องที่ BSP จอง |
| `scb5-lock` | planned | สองคอร์ประสาน SCB5 ด้วย hardware semaphore และหยุดกิจกรรม SCB IRQ ก่อนปลด |

## บริการและ middleware

| คอมโพเนนต์ | สถานะในบัญชี | คอร์และการทำงาน | ไลบรารีหรือแนวทาง |
| --- | --- | --- | --- |
| `console`, `led`, `button` | verified | CM33_NS bare metal | บริการพื้นฐาน |
| `sensor-hub` | planned | CM33_NS bare metal หรือ FreeRTOS | ใช้ BSP เซนเซอร์และ `sensor_auto_task.c` เป็นแนวทาง |
| `storage-littlefs` | planned | CM33_NS ทั้งสองแบบ | `mtb-littlefs` และ `serial-memory`, CE filesystem-littlefs-freertos |
| `usb-cdc` | planned | CM33_NS ทั้งสองแบบ | `emusb-device`, CE usb-device-hid-mouse |
| `lvgl-ui` | verified | CM55 bare metal | LVGL 9.5.0 ใช้ `display-dsi` และ `touch-ft5406` โดย `lvgl-demo` ผ่าน 9/9 และ `lvgl-ui-app` ผ่าน 26/26 |
| `wifi-mqtt` | planned | CM33_NS FreeRTOS | `wifi-core-freertos-lwip-mbedtls`, `mqtt`, CE wifi-mqtt-client |
| `ml-deepcraft` | planned | CM55 ทั้งสองแบบ | `ml-middleware` / TFLM, CE ml-deepcraft-deploy-motion ใช้ Debug หาก GCC ล้มเหลวใน RELEASE |

งานภายหลัง ได้แก่ BLE ด้วย btstack-integration v7 บน FreeRTOS, OPTIGA Trust M v5 ที่อาจต้องมี I²C PAL [U], TF-M/MCUboot ที่กระทบ `proj_cm33_s` และผังหน่วยความจำ, low power ด้วย syspm callbacks แล้วจึง lpa และ virtual connectivity manager สำหรับ Wi-Fi จาก CM55

## ลำดับพัฒนาที่เสนอไว้

1. Bring-up ของ `ai-kit-board`, bare metal, คอนโซล, LED และปุ่มผ่านบน TESAIoT แล้ว
2. BSP ยืนยัน `i2c-scb0` กับเซนเซอร์และ `qwa309-pots` แล้ว ไดรเวอร์ปุ่มหมุนตั้ง SAR ของ BSP ใหม่ขณะรัน ส่วน LED matrix ของ QWA309 และไดรเวอร์บอร์ดฐานรุ่น CM55 ยังต้องทดสอบ build พฤศจิกายนบนบอร์ด
3. ยืนยัน `ipc-mailbox` และ FreeRTOS ทั้งสองคอร์ใน `rtos-dual` แล้ว ส่วน `ipc-pipes` ยัง planned
4. ยืนยัน `display-dsi` และ `lvgl-ui` ในแอปจอแบบ bare metal แล้ว ดูงานค้างสำหรับ `sensor-hub`, `storage-littlefs`, `usb-cdc`, `wifi-mqtt` และ `ml-deepcraft`
5. ภายหลังพิจารณา security, low power และ BLE

แต่ละขั้นให้ทำคอมโพเนนต์ ตรวจด้วย `components.py check` สร้างโดยไม่มี warning เพื่อบันทึกสถานะ built ทดสอบบนบอร์ดเพื่อบันทึก verified และใส่หลักฐานในฟิลด์ `verified` ของ manifest ดูผลล่าสุดก่อนใช้ลำดับเดิม [รายการงานค้าง](jobs-to-be-done.th.md)
