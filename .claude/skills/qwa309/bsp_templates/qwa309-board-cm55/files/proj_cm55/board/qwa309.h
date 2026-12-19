/*******************************************************************************
* File Name : qwa309.h
*
* Layer 1 - board extras of the TESAIoT QWA309 base board (not in the AI-Kit
* BSP). Include it ONLY from board/ code that drives a base-board part (pots,
* SW4/SW5, header UART/SPI/GPIO, CAN, LED matrix, CapSense ...).
*
* Board-scope gate (compile time): the bare PSOC Edge E84 AI Kit
* (BOARD_KIT_PSE84_AI) cannot reach these parts - building such code for it
* stops here. Re-create the app with board id "tesaiot". Same rule as
* scripts/board_gate.py (prompt hook, new_app.sh, build.sh).
* Pins and names: TESAIoT SDK firmware (hardware reference; schematic QWA309 V3_P1) - see the
* qwa309 pack, boards/tesaiot/README.md.
*******************************************************************************/
#ifndef QWA309_H
#define QWA309_H

/* Core-neutral: the same file ships for CM33_NS (qwa309-board, with board.h) and
 * CM55 (qwa309-board-cm55, with board55.h) - keep both copies identical.
 * new_app.sh passes -DBOARD_<ID> to both cores' Makefiles. */
#if defined(__has_include)
  #if __has_include("board.h")
    #include "board.h"
    #define QWA309_DELAY_MS(ms)     board_delay_ms(ms)
  #elif __has_include("board55.h")
    #include "board55.h"
    #define QWA309_DELAY_MS(ms)     board55_delay_ms(ms)
  #endif
#else
  #include "board.h"
  #define QWA309_DELAY_MS(ms)       board_delay_ms(ms)
#endif

#if !defined(BOARD_HAS_QWA309) && !defined(BOARD_TESAIOT)
#error "BOARD GATE: QWA309 base-board part used, but this app is not built for the TESAIoT Dev Kit (board id tesaiot). The bare PSOC Edge E84 AI Kit cannot reach base-board parts - re-create the app with: new_app.sh tesaiot <app>"
#endif
#if !defined(QWA309_DELAY_MS)
#error "qwa309.h: neither board.h (ai-kit-board, CM33_NS) nor board55.h (cm55-board, CM55) is in this project"
#endif

/* Buttons SW4 = P17.5, SW5 = P17.7 (TESAIoT SDK names, production silkscreen):
 * active low, MCU pull-up, = DVP camera RESET / PWDN nets
 * (read "pressed" while the camera is fitted). P17.5 is also USB-host VBUS en. */
#define QWA309_SW4_PORT_NUM     (17U)
#define QWA309_SW4_PIN          (5U)
#define QWA309_SW5_PORT_NUM     (17U)
#define QWA309_SW5_PIN          (7U)

/* Pots VR1..VR4 = P15.4..P15.7 = SAR ch 4..7 (0-1.8 V), schematic numbering (TESAIoT
 * SDK). The PCBA silkscreen swaps the VR1/VR2 labels: the knob printed "VR2" is VR1. */
#define QWA309_POT_PORT_NUM     (15U)
#define QWA309_POT_CHANNELS     { 4U, 5U, 6U, 7U }   /* VR1, VR2, VR3, VR4 */

/* Header UART (Arduino D0/D1): SCB9, P15.0 RX / P15.1 TX - not the console */
#define QWA309_UART_SCB_NUM     (9U)
#define QWA309_UART_PORT_NUM    (15U)
#define QWA309_UART_RX_PIN      (0U)
#define QWA309_UART_TX_PIN      (1U)

/* Header digital pins Arduino D2..D9 (schematic V3_P1 via the SDK Arduino map).
 * All pass a TXB0106 level shifter (MCU 1.8 V / header 3.3 V): no pull stiffer
 * than ~50 kOhm, never 5 V. D2 (P13.0) / D3 (P13.5) outputs do not latch
 * (erratum, proven on HW by the SDK team) - inputs only. */
#define QWA309_HDR_FIRST_D      (2U)
#define QWA309_HDR_PORTS        { 13U, 13U, 13U, 13U, 13U, 13U, 15U, 15U }  /* D2..D9 */
#define QWA309_HDR_PINS         {  0U,  5U,  6U,  4U,  3U,  7U,  3U,  2U }  /* D2..D9 */
#define QWA309_HDR_OUT_ERRATUM  { true, true, false, false, false, false, false, false }

/* Header PWM: TCPWM0 counter 5 -> line P13.3 (D6), complement P13.4 (D5) */
#define QWA309_PWM_TCPWM_CNT    (5U)

/* CAN (SN65HVD230): CANFD0 channel 1, P16.2 RX / P16.3 TX = DVP camera D2/D3 */
#define QWA309_CAN_CHANNEL      (1U)
#define QWA309_CAN_PORT_NUM     (16U)
#define QWA309_CAN_RX_PIN       (2U)
#define QWA309_CAN_TX_PIN       (3U)

/* Header I2C (Arduino A4/A5) = SCB5 P17.1 SDA / P17.0 SCL, 3.3 V, shared with
 * display touch; 7-bit addresses of the base-board parts on it */
#define QWA309_I2C_ADDR_CAPSENSE    (0x08U)
#define QWA309_I2C_ADDR_LED_MATRIX  (0x10U)
#define QWA309_I2C_ADDR_OPTIGA      (0x30U)

#endif /* QWA309_H */
