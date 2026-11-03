// Case studies based on local source archives reviewed for this portfolio.
const projectAnalyses = {
  "SpeakDroid": {
    "summary": "Offline voice-controlled Battle Droid built on the ESP32-S3-Korvo-2, combining speech recognition, twenty embedded sound clips, a WS2812B ring and physical controls.",
    "stack": [
      "C",
      "ESP32-S3-Korvo-2",
      "ESP-IDF",
      "ESP-SR",
      "FreeRTOS",
      "RMT / WS2812B"
    ],
    "flow": [
      "Microphones",
      "Audio front-end",
      "WakeNet / MultiNet",
      "Confidence filter",
      "Command queue",
      "Sound + LED response"
    ],
    "sections": [
      {
        "title": "Purpose and interaction",
        "paragraphs": [
          "SpeakDroid turns an embedded audio development board into an interactive character. After the wake phrase “Hi ESP”, it responds to a fixed English vocabulary: hi droid, attack, stop, status, what was that, oh no, ouch, roger roger, no droid, astro droid and random sound. Recognition runs locally using ESP-SR; the interaction does not require a cloud speech API.",
          "The first wake detection disables WakeNet and leaves command mode active. Each accepted command selects an audio response and a matching ring color. “Stop” selects a themed response; it is not an emergency stop or a general interruption mechanism for ongoing audio."
        ]
      },
      {
        "title": "Speech pipeline and confidence handling",
        "paragraphs": [
          "droid_voice.c separates microphone feeding, recognition and response processing into FreeRTOS tasks. A queue of four command IDs decouples recognition from playback. Detections with confidence at least 0.55 are accepted immediately. Scores from 0.14 up to 0.55 require three detections of the same command; scores below 0.14 are ignored.",
          "An orange LED indicates a pending confirmation. Changing the candidate resets its count, and the confirmation expires after 18 seconds without another matching detection. The response path checks playback state to reduce the chance that the Droid interprets its own speaker output as a new command."
        ]
      },
      {
        "title": "Audio, LEDs and hardware initialization",
        "paragraphs": [
          "droid_audio.c exposes twenty named WAV assets embedded by CMake. It finds the WAV data chunk, streams PCM in chunks of up to 1,024 bytes and initializes board audio at 16 kHz, mono, 16-bit. Volume starts at 80 and changes by ten within the range 0–100. Groups of clips give some commands a random response.",
          "app_main initializes the codec before the LED ring because GPIO18 first serves the audio setup I²C clock and is then reassigned to the WS2812B RMT transmitter. A red/green/blue/white startup sequence checks the ring. The LED driver and board wiring must preserve this initialization order."
        ]
      },
      {
        "title": "Modules and alternative controls",
        "paragraphs": [
          "main/audio manages clips and volume; main/voice handles ESP-SR; main/led drives the ring; main/buttons reads onboard controls; main/commands parses terminal commands. The PLAY button requests a random clip, while VOL+ and VOL− adjust volume. The serial interface supports help, sounds, play <asset>, themed commands and volume changes.",
          "This modular structure demonstrates task coordination, embedded resource handling and integration of speech models with physical feedback. It recognizes predefined intents rather than producing open-ended conversational answers."
        ]
      }
    ],
    "run": "Use the ESP-IDF environment and board configuration supplied with the project. Connect the Korvo-2 and the ring as defined in the LED driver, build the firmware, then flash and monitor the actual serial port.\n\nidf.py build\nidf.py -p <PORT> flash monitor\n\nSay “Hi ESP” once, then try “status”, “roger roger” or a terminal command such as “sounds”.",
    "limitations": [
      "SET, REC and MUTE are reserved in the application loop.",
      "The implemented response path plays prerecorded WAV files. Wi-Fi, BLE, motor control and dynamic text-to-speech are not integrated into that path.",
      "The confidence thresholds are configuration choices in the code; no measured recognition-accuracy benchmark was supplied."
    ],
    "reviewed": true,
    "sourceFiles": [
      {
        "path": "main/main.c",
        "line": 1
      },
      {
        "path": "main/voice/droid_voice.c",
        "line": 1
      },
      {
        "path": "main/audio/droid_audio.c",
        "line": 1
      },
      {
        "path": "main/commands/droid_commands.c",
        "line": 1
      },
      {
        "path": "main/led/droid_led.c",
        "line": 1
      },
      {
        "path": "main/CMakeLists.txt",
        "line": 1
      }
    ]
  },
  "ECG-Intelligent-Arrhythmia-Monitor": {
    "summary": "ECG acquisition prototype combining an ESP32-S3, AD8232, ADS1115 and OLED with signal processing, desktop monitoring and Python heartbeat classification.",
    "stack": [
      "C++ / Arduino",
      "ESP32-S3",
      "AD8232 / ADS1115",
      "FreeRTOS",
      "Python",
      "TensorFlow / Keras",
      "scikit-learn"
    ],
    "flow": [
      "AD8232 signal",
      "ADS1115 conversion",
      "Filtering + R-peaks",
      "BPM / RR + OLED",
      "USB serial",
      "Desktop CNN + quality analysis"
    ],
    "sections": [
      {
        "title": "Purpose and system boundaries",
        "paragraphs": [
          "The project connects physical ECG acquisition to two visualization paths: a standalone OLED status display and computer-based monitors. The firmware reads an external ADS1115 ADC, tracks electrode disconnection and estimates heartbeat timing. Python tools add live plots, data capture, machine-learning experiments and replay of MIT-BIH-derived beats.",
          "The active main.cpp path performs acquisition and heart-rate processing. The actual CNN runs in desktop Python. ecg_ai.cpp contains an explicit mock classifier based on peak amplitude and a fixed 0.80 confidence; embedding a model header does not execute the neural network on the ESP32."
        ]
      },
      {
        "title": "Acquisition and digital signal processing",
        "paragraphs": [
          "main.h configures a target sampling rate of 250 Hz and serial communication at 115200 baud. A FreeRTOS task reads the ADS1115, checks the AD8232 LO+ and LO− pins, filters samples and feeds ecg_processing_update. Lead-off detection requires a counter to reach eight readings, reducing sensitivity to short glitches.",
          "The detector is inspired by Pan–Tompkins: low-pass smoothing, derivative, derivative smoothing, squaring, moving-window integration, adaptive signal/noise thresholding and a refractory interval. Accepted R-peaks update RR history; BPM is derived from the mean interval. A further median history and limited rate of change smooth the displayed value. OLED refresh occurs approximately every 500 ms."
        ]
      },
      {
        "title": "Serial modes and desktop interfaces",
        "paragraphs": [
          "MODE_DOCTOR selects human-readable LOG output; MODE_AI selects DATA records containing time, raw and processed values, detected peaks, BPM and status. doctor_ecg_monitor.py provides a terminal-style Tkinter interface, while realtime_ai_monitor.py and realtime_honest_monitor.py visualize data and load trained models.",
          "DEMO_NORMAL, DEMO_BRADY and DEMO_TACHY generate artificial presentation data and predefined heart-rate values. DEMO_OFF returns to physical acquisition. These demonstrations are separate from measured electrode recordings; the OLED identifies demo mode."
        ]
      },
      {
        "title": "Machine-learning pipeline and artifacts",
        "paragraphs": [
          "build_heartbeat_dataset.py reads MIT-BIH records through WFDB, segments windows around annotated R-peaks and saves arrays and metadata. The training script encodes labels and uses a stratified 80/20 beat split. Its CNN has three Conv1D blocks with 32, 64 and 128 filters, batch normalization and pooling, followed by dense layers, dropout and a softmax output for normal, supraventricular and ventricular beats.",
          "Training uses Adam, categorical cross-entropy, ten epochs and batches of 256. The repository also contains a Random Forest signal-quality model, feature-based experiments, Keras models, a TFLite export and a conversion tool for C arrays. The desktop monitor normalizes and resamples beats to 252 samples before inference and uses a 0.70 confidence threshold."
        ]
      },
      {
        "title": "How to interpret the recorded results",
        "paragraphs": [
          "reports/results_summary.txt records 100,610 beats and an accuracy of 0.9953. These are repository-reported results, not a measurement reproduced for this portfolio. evaluate_heartbeat_model.py predicts over the complete saved dataset, whereas train_heartbeat_cnn.py creates a held-out beat split. The full-dataset figure therefore must not be presented as independent test-set or patient-independent accuracy.",
          "The source contains signal-quality handling because low-cost physical captures can differ from curated training data. Training, live acquisition and replay tools have different roles, so a successful replay does not by itself validate performance on a new person’s real signal."
        ]
      }
    ],
    "run": "Build and upload using the supplied PlatformIO configuration and the matching ESP32-S3 wiring. Install the Python requirements and pyserial, then select the connected port in a desktop monitor.\n\npython -m pip install -r requirements.txt\npython -m pip install pyserial\npython tools/doctor_ecg_monitor.py\n\nFor desktop CNN monitoring, use tools/realtime_honest_monitor.py with the trained model and encoder present. Rebuilding the training dataset requires the MIT-BIH source records under data/raw/mit_bih before running build_heartbeat_dataset.py and train_heartbeat_cnn.py.",
    "limitations": [
      "Firmware CNN inference is not implemented in the reviewed active acquisition path.",
      "Sampling is a target controlled by a software loop and ADC access, not a measured timing guarantee.",
      "Some scripts hard-code serial ports. main.h also contains older lead-off pin constants; the active main.cpp uses GPIO4 and GPIO5.",
      "This is an experimental acquisition and classification prototype; the supplied experiments do not establish clinical diagnostic performance."
    ],
    "reviewed": true,
    "sourceFiles": [
      {
        "path": "src/main.cpp",
        "line": 1
      },
      {
        "path": "src/ecg_processing.cpp",
        "line": 1
      },
      {
        "path": "src/ecg_ai.cpp",
        "line": 1
      },
      {
        "path": "include/main.h",
        "line": 1
      },
      {
        "path": "tools/train_heartbeat_cnn.py",
        "line": 1
      },
      {
        "path": "tools/evaluate_heartbeat_model.py",
        "line": 1
      },
      {
        "path": "tools/realtime_honest_monitor.py",
        "line": 1
      },
      {
        "path": "reports/results_summary.txt",
        "line": 1
      }
    ]
  },
  "Palettiseur-System": {
    "summary": "STM32F072 palletizing controller that coordinates conveyors, box pairs, a pusher, a lift and pallet transport through FreeRTOS and a Factory I/O serial bridge.",
    "stack": [
      "C",
      "STM32F072",
      "FreeRTOS",
      "UART / DMA",
      "Factory I/O",
      "STM32CubeIDE"
    ],
    "flow": [
      "Box generation",
      "Pair detection",
      "Pusher cycle",
      "Six-box layer",
      "Lift + clamp + gate",
      "Pallet discharge"
    ],
    "sections": [
      {
        "title": "Industrial process",
        "paragraphs": [
          "The application orchestrates a simulated palletizing station rather than a single motor. Conveyors feed boxes and empty pallets. The entrance gate groups boxes into pairs; a pusher advances each pair. Three pushes form a layer of six boxes, and two layer events drive the lift’s loading sequence before a completed pallet is released.",
          "The box generator requests a 250 ms creation pulse every ten seconds. Gate and lift tasks combine sensor events with explicit settling delays to coordinate movement. The first lift phase clamps before opening the gate, waits for the drop and moves down to provide clearance before closing."
        ]
      },
      {
        "title": "Seven cooperating tasks",
        "paragraphs": [
          "app/src/main.c creates tasks for command writing, sensor reading, box generation, gate control, pair pushing, lift control and pallet movement. Commands enter xComQueue as a mask and requested state. Subscription requests enter xSubcribeQueue and describe a sensor condition plus the semaphore to release.",
          "vTaskRead polls subscribed conditions approximately every 200 ms and signals the waiting subsystem. The pusher waits for its home-limit transitions, then counts successful cycles. After the third pair it signals the lift. This separates the physical sequence into cooperating stateful activities instead of one large polling loop."
        ]
      },
      {
        "title": "Communication and low-level integration",
        "paragraphs": [
          "vTaskWrite maintains a 32-bit actuator image. It clears the requested mask, applies the new state and serializes a seven-byte frame: actuator tag, four data bytes, a CRC placeholder and a newline. USART2 transmission uses DMA and completion semaphores. A console mutex coordinates access to the shared communication path.",
          "bsp/src/factory_io.c extracts sensor bits from the receive buffer; events.h maps named sensors and actuators to protocol bits. CMSIS startup code, the BSP, FreeRTOS and TraceRecorder provide the surrounding embedded infrastructure. Trace recording is present, but its startup call is commented out in main."
        ]
      },
      {
        "title": "Engineering scope",
        "paragraphs": [
          "The project demonstrates concurrency, asynchronous I/O and event-driven synchronization against a simulated industrial process. The application is coauthored by Andrew Santos Machado and Guilherme Martins Specht, as credited in the supplied README. The bundled kernel and tracing libraries support the application and are not the project’s original control logic."
        ]
      }
    ],
    "run": "Import the embedded project into STM32CubeIDE, build for the supplied STM32F072 target and flash the board. In Factory I/O, load the corresponding palletizing scene and configure the serial bridge and port to match the firmware. Start the bridge and simulation, then observe the sensors, pusher cycles and lift sequence. Hardware and the matching scene/bridge configuration are required; this is not a desktop-only C program.",
    "limitations": [
      "The transmitted CRC byte is set to zero and explicitly marked as not implemented.",
      "Several movements use fixed delays and indefinite semaphore waits; a missing expected sensor event can stall a sequence.",
      "Command queues are bounded, and many sends use zero wait without checking the return value. Queue pressure and sensor-failure recovery need separate validation."
    ],
    "reviewed": true,
    "sourceFiles": [
      {
        "path": "app/src/main.c",
        "line": 1
      },
      {
        "path": "app/inc/events.h",
        "line": 1
      },
      {
        "path": "bsp/src/factory_io.c",
        "line": 1
      },
      {
        "path": "bsp/src/bsp.c",
        "line": 1
      },
      {
        "path": "app/inc/FreeRTOSConfig.h",
        "line": 1
      },
      {
        "path": "README.md",
        "line": 1
      }
    ]
  },
  "POO-RPG": {
    "summary": "C++17 terminal RPG with map exploration, four character classes, dice-based movement, turn-based combat, inventory, items and a merchant.",
    "stack": [
      "C++17",
      "Object-oriented design",
      "STL",
      "Make",
      "Terminal interface"
    ],
    "flow": [
      "Choose a class",
      "Load text map",
      "Roll movement dice",
      "Explore / collect",
      "Turn-based combat",
      "Defeat every enemy"
    ],
    "sections": [
      {
        "title": "Gameplay and rules",
        "paragraphs": [
          "The player chooses a knight, sorcerer, archer or thief, each with different life, mana, strength, dexterity and luck. A six-sided die determines the number of movement steps for a turn. WASD chooses the direction, walls block movement and invalid moves do not consume a step.",
          "Entering an enemy tile begins turn-based combat. Light attacks provide ordinary damage, heavy attacks cause the player to skip the next attack turn, and magic consumes mana. Luck can add bonus damage. The player can use inventory items or flee; surviving enemies remain on the map."
        ]
      },
      {
        "title": "Map, progression and economy",
        "paragraphs": [
          "Board reads text maps and translates symbols into terminal emoji: H is the hero, # is a wall, . is floor, I is an item and G/N/O/S represent enemy types. Game currently loads Maps/Map3.txt; two other maps are supplied. A defeated enemy is removed, grants gold and triggers a check for victory.",
          "Found items can restore life or increase damage. Inventory stores items, while Merchant handles purchases using the player’s gold. Victory occurs when no enemy tiles remain; death produces a game-over screen and remaining character statistics."
        ]
      },
      {
        "title": "Class architecture",
        "paragraphs": [
          "Entity holds shared name, life and strength state; Player and Enemy specialize it. Attack encapsulates attack information, while Item and Inventory model consumables and collections. Board owns map operations, Dice handles random rolls, Merchant owns shop interactions and Game coordinates menus, movement and combat.",
          "The project uses inheritance for shared character state and composition for the player’s inventory and attacks. It separates domain objects from orchestration and file loading. The supplied Makefile discovers sources across module directories and builds a C++17 executable named rpg."
        ]
      }
    ],
    "run": "Use g++ with C++17 and GNU Make in a POSIX-compatible terminal, such as Linux or WSL. Run from the repository root so the Maps directory is found.\n\nmake\n./rpg\n\nChoose a class, then use the numbered menus. Movement uses w/a/s/d followed by Enter. To select another supplied map, change the loadMap call in Game/Game.cpp.",
    "limitations": [
      "The game uses system(\"clear\"), so an unmodified Windows console needs an appropriate shell or a small portability adjustment.",
      "There is no save/load progression or graphical game engine in the reviewed implementation.",
      "Map-file error handling and many numeric menus are minimal; malformed input and missing assets need additional handling."
    ],
    "reviewed": true,
    "sourceFiles": [
      {
        "path": "Game/Game.cpp",
        "line": 1
      },
      {
        "path": "Board/Board.cpp",
        "line": 1
      },
      {
        "path": "Player/Player.cpp",
        "line": 1
      },
      {
        "path": "Entity/Entity.hpp",
        "line": 1
      },
      {
        "path": "Merchant/Merchant.cpp",
        "line": 1
      },
      {
        "path": "Inventory/Inventory.cpp",
        "line": 1
      },
      {
        "path": "Makefile",
        "line": 1
      }
    ]
  },
  "Digicode": {
    "summary": "VHDL access-code controller for a Basys 3 FPGA, with a configurable four-symbol sequence, finite-state validation, LEDs and a multiplexed seven-segment display.",
    "stack": [
      "VHDL",
      "FPGA / Basys 3",
      "Finite-state machines",
      "Seven-segment display",
      "Simulation testbenches"
    ],
    "flow": [
      "Switch-defined code",
      "Button symbol",
      "Pulse generation",
      "Sequence state machine",
      "Entry registers",
      "LED / display feedback"
    ],
    "sections": [
      {
        "title": "Code entry and validation",
        "paragraphs": [
          "Eight switches encode four consecutive two-bit symbols. Button inputs are converted to a two-bit value and compared with the corresponding switch pair: bits 7–6, 5–4, 3–2 and 1–0. Reset returns the controller to its initial state; successive button pulses advance entry.",
          "The simpler sources_1/new controller tracks correct progress through S0–S4 and tracks mismatches through E1–E4. A successful full sequence drives the success LED; an incorrect completed entry drives the error LED. Keeping error states for the remaining positions prevents a partial mismatch from being treated as a successful code."
        ]
      },
      {
        "title": "Datapath and display modules",
        "paragraphs": [
          "digicode_top connects the clock divider, pulse generator, display-scan counter, input registers, validation controller, anode management and hexadecimal segment decoder. The four stored symbols share one segment bus and are shown by selecting each display digit in turn.",
          "The imported variant adds a message register and a longer state machine with INIT, SHOW_MSG, PASS and FAIL states. Encoded scrolling messages represent “ENTRER LE CODE”, “OK” and “ERREUR”. Message completion gates state progression so the feedback can finish before the next entry cycle."
        ]
      },
      {
        "title": "Simulation and source organization",
        "paragraphs": [
          "The sim_1/imports/new directory contains benches for clock division, pulse generation, counting, multiplexing, input registers, anodes and top-level behavior. The top-level bench applies reset, programs x24 for the sequence 0–2–1–0, then supplies correct and incorrect button sequences.",
          "The archive retains two versions of several entity names under sources_1/new and sources_1/imports/new. Their port names differ. A coherent source set and matching top-level/testbench must be selected in the FPGA project; compiling every version into one work library is not a valid build recipe."
        ]
      }
    ],
    "run": "Create or open a Basys 3 project in the FPGA toolchain. Select one coherent family of VHDL sources, add the matching board pin constraints and choose its top-level entity. Simulate the corresponding benches before synthesis and programming. Configure the target code with the switches, reset the controller and enter the four symbols with the buttons.",
    "limitations": [
      "The code is an educational digital controller; it does not include a physical lock actuator, encrypted storage or an attempt-rate lockout.",
      "Duplicate entities and mismatched variant interfaces require deliberate source selection.",
      "Some combinational controller branches do not assign every output, so latch inference and timing should be checked in synthesis.",
      "The supplied benches provide stimuli; their existence is not a claim that FPGA simulation or hardware validation was rerun here."
    ],
    "reviewed": true,
    "sourceFiles": [
      {
        "path": "sources_1/new/digicode_top.vhd",
        "line": 1
      },
      {
        "path": "sources_1/new/digicode_control.vhd",
        "line": 1
      },
      {
        "path": "sources_1/imports/new/digicode_control.vhd",
        "line": 1
      },
      {
        "path": "sources_1/imports/new/msg_reg.vhd",
        "line": 1
      },
      {
        "path": "sim_1/imports/new/digicode_top_tb.vhd",
        "line": 1
      }
    ]
  },
  "Sistemas-Embarcados": {
    "summary": "Two UCX/OS studies: a least-laxity real-time scheduler and a memory-mapped 3DES driver with ECB, CBC and CTR modes for an HF-RISC-V system.",
    "stack": [
      "C",
      "UCX/OS",
      "RISC-V",
      "Memory-mapped I/O",
      "3DES hardware",
      "VHDL / GHDL"
    ],
    "flow": [
      "UCX task API",
      "Custom scheduling or device API",
      "Kernel / MMIO integration",
      "Simulation",
      "Console observations"
    ],
    "sections": [
      {
        "title": "T1 — real-time scheduler integration",
        "paragraphs": [
          "rtsched.c installs our_sched through kcb->rt_sched. Each real-time task stores period, execution capacity, remaining budget and next activation. On a scheduling decision, the code accounts for the previously running task, replenishes eligible periodic budgets and chooses the ready task with the smallest computed laxity.",
          "Five supplied configurations explore low load, moderate load, high load, seven real-time tasks with one best-effort task and an overloaded task set. The default app_main selects the first configuration. Demonstration tasks print their IDs and counters and call ucx_task_wfi. This is kernel integration, distinct from the standalone C++ LST timeline simulator."
        ]
      },
      {
        "title": "T2 — hardware cryptography driver",
        "paragraphs": [
          "tdes_driver.h maps control, three key pairs, input and output registers starting at 0xe7000000. Each hardware block contains eight bytes. The C driver toggles reset/key/data control bits and reads the accelerator’s output rather than implementing DES rounds in software.",
          "ECB handles each block independently. CBC XORs plaintext with the IV or preceding ciphertext before encryption and reverses that chaining for decryption. CTR encrypts an incrementing two-word counter and XORs the keystream with input, using the same operation for encryption and decryption. ECB/CBC round output up to a block boundary and zero-fill a partial plaintext block."
        ]
      },
      {
        "title": "Device API and test application",
        "paragraphs": [
          "The driver implements init, open, close, read and write through the UCX device API. Open reserves the device for a task ID; writes carry a configuration structure followed by payload bytes, and reads retrieve and release the processed buffer. Scheduling/critical-section macros protect parts of this state.",
          "tdes_app.c defines three demonstration keys plus IV/nonce values and runs encrypt/decrypt cycles for ECB, CBC and CTR. It prints hexdumps and compares the recovered bytes with the original message. commands.txt describes the UCX RISC-V build and GHDL waveform workflow, and the archive includes a SoC testbench."
        ]
      }
    ],
    "run": "Use the UCX/OS and HF-RISC platform expected by the includes and hardware map. Integrate T1/rtsched.c as the scheduler application, or register the T2 driver and test application in that environment. The supplied workflow begins with:\n\nmake ucx ARCH=riscv/hf-riscv-e\nmake tdes_driver\n\nIt then copies the generated program into the HF-RISC software directory and runs the GHDL simulation target. The standalone archive does not contain the full external UCX/SoC environment.",
    "limitations": [
      "The scheduler’s unsigned tick/budget arithmetic needs review when laxity becomes negative; priority structures are local to test setup functions and their lifetime also needs checking against the UCX API.",
      "The driver uses a fixed microsecond delay rather than polling the defined ready bit.",
      "ECB/CBC require complete ciphertext blocks for decryption; zero padding does not preserve an unambiguous original length.",
      "Keys and IV/nonce values in the application are fixed demonstration constants."
    ],
    "reviewed": true,
    "sourceFiles": [
      {
        "path": "T1/rtsched.c",
        "line": 1
      },
      {
        "path": "T2/tdes_driver.h",
        "line": 1
      },
      {
        "path": "T2/tdes_driver.c",
        "line": 1
      },
      {
        "path": "T2/tdes_app.c",
        "line": 1
      },
      {
        "path": "T2/commands.txt",
        "line": 1
      },
      {
        "path": "T2/hf-riscv_basic_soc_tdes_tb.vhd",
        "line": 1
      }
    ]
  },
  "Gerenciamento-de-Memoria-PSB": {
    "summary": "Interactive memory-pool allocator in C comparing First Fit, Best Fit and Worst Fit, with block release, allocation listings, statistics and a textual memory layout.",
    "stack": [
      "C",
      "Pointers",
      "Linked lists",
      "Dynamic allocation",
      "Memory fragmentation"
    ],
    "flow": [
      "Create pool",
      "Choose strategy",
      "Search free list",
      "Split selected block",
      "Track allocation",
      "Release / inspect"
    ],
    "sections": [
      {
        "title": "Purpose and model",
        "paragraphs": [
          "The program obtains a contiguous pool with malloc and then manages suballocations inside it. Instead of calling system malloc for each requested payload, it searches its own free-block list. Metadata records the start address, size and next pointer for each free or allocated block.",
          "mymemory_t owns the pool, total capacity, free list, allocated list and selected policy. The menu initializes a pool, allocates a requested byte count, releases a block by its hexadecimal starting address, displays allocations, prints statistics and memory layout, then frees resources on exit."
        ]
      },
      {
        "title": "Allocation strategies and release",
        "paragraphs": [
          "First Fit takes the first sufficiently large block in the current linked-list order. Best Fit scans for the smallest block that can satisfy the request; Worst Fit selects the largest. All three allocate from the selected block’s start and retain a smaller remainder when its capacity exceeds the request.",
          "Allocated records are inserted at the head of the allocated list. Free validates that the address exactly matches an allocation’s start, removes that record and moves it to the head of the free list. An invalid or interior pointer is reported instead of being released. A request returns NULL when no individual free block is large enough."
        ]
      },
      {
        "title": "Observability and concepts demonstrated",
        "paragraphs": [
          "mymemory_display prints current allocations. mymemory_stats sums allocated bytes and counts allocations, derives total free space and attempts to report the largest contiguous free extent and number of fragments. print_memory_layout constructs temporary records and prints start/end addresses, sizes and free/allocated state.",
          "The project exposes the difference between total free bytes and the size of an available contiguous block. It also demonstrates pointer-to-pointer list updates, splitting, resource ownership and the tradeoffs between allocation policies. The source credits Eduardo Camana, Guilherme Specht and Isabella Cunha."
        ]
      }
    ],
    "run": "Compile the supplied C implementation and run the terminal menu. No external library is used beyond the C standard library.\n\ncc -std=c11 mymemory.c -o mymemory\n./mymemory\n\nChoose option 1 to set pool size and policy (0 First Fit, 1 Best Fit, 2 Worst Fit), allocate several differently sized blocks, release one using its printed start address and compare the statistics and layout.",
    "limitations": [
      "Free does not coalesce adjacent blocks in the allocator’s actual free list. Displaying combined regions does not make them available as one larger allocation.",
      "Lists are maintained by insertion order rather than sorted address order, but parts of layout/statistics logic assume neighboring address order; those reports can be misleading after several operations.",
      "The allocator does not enforce payload alignment, reject every invalid size or check every metadata allocation failure. It is a teaching allocator rather than a drop-in replacement for malloc."
    ],
    "reviewed": true,
    "sourceFiles": [
      {
        "path": "mymemory.h",
        "line": 1
      },
      {
        "path": "mymemory.c",
        "line": 1
      }
    ]
  },
  "Crossword-AI": {
    "summary": "Python crossword-filling solver using a Trie, wildcard pattern matching, placement heuristics and recursive backtracking to satisfy crossing-word constraints.",
    "stack": [
      "Python",
      "Trie",
      "Backtracking",
      "Constraint search",
      "Logging"
    ],
    "flow": [
      "Load dictionary + grid",
      "Find word slots",
      "Build letter patterns",
      "Query Trie",
      "Place / backtrack",
      "Validate + save"
    ],
    "sections": [
      {
        "title": "Problem and inputs",
        "paragraphs": [
          "The program fills a crossword grid from a supplied dictionary. A dot marks a blocked cell and a question mark marks an empty letter. Horizontal and vertical runs longer than one cell are candidate word slots; letters already placed constrain every crossing.",
          "main.py loads src/files/lista_palavras.txt and grids/grid-0.txt, builds the dictionary structure and launches fill_grid_max. Eight sample grids are included. A successful solution is written to src/files/resultado.txt, and a logger records placements, removals and the evolving grid."
        ]
      },
      {
        "title": "Trie and heuristic search",
        "paragraphs": [
          "trie.py inserts words character by character and marks word endings. search_with_pattern recursively follows fixed letters; a question mark explores all children at that position. This returns dictionary candidates with exactly the required length and existing-letter pattern.",
          "grid.py identifies slots and ranks them by intersections, length and fixed letters. The initial greedy pass prioritizes intersections and longer runs. Candidate words are ordered using vowel count and penalties for special characters or digits. The solver avoids reusing words already recorded in used_words."
        ]
      },
      {
        "title": "Backtracking and consistency checks",
        "paragraphs": [
          "When the greedy pass stalls, solve recursively tries candidates, places one, explores the result and removes it on failure while preserving letters shared with other placed words. It tracks attempted and removed words, limits retries and can remove blocking crossing words to reopen a difficult area.",
          "A grid is accepted only after every remaining horizontal and vertical word validates against the Trie. This is symbolic AI/search: it uses explicit constraints and heuristics rather than a neural model, natural-language clue understanding or model training."
        ]
      }
    ],
    "run": "Provide a dictionary file at src/files/lista_palavras.txt with one word per line; it is not included in the ZIP. Run from the repository root:\n\npython src/main.py\n\nThe selected grid is currently hard-coded in main.py. Change that path to try grids/grid-1.txt through grid-7.txt, and ensure dictionary capitalization matches any fixed grid letters. The reviewed solver uses Python’s standard library.",
    "limitations": [
      "The supplied archive omits the dictionary, so the default run cannot solve a grid until that input is provided.",
      "Mutable default arguments in the recursive solver can retain state between runs in the same interpreter.",
      "Retry caps and global exclusions can prune useful candidates. The code accepts a max_depth parameter without enforcing a matching recursion stop; completeness and performance are not guaranteed.",
      "Grid loading assumes a nonempty rectangular input, and there is no GUI or clue-based interpretation."
    ],
    "reviewed": true,
    "sourceFiles": [
      {
        "path": "src/main.py",
        "line": 1
      },
      {
        "path": "src/solver.py",
        "line": 1
      },
      {
        "path": "src/trie.py",
        "line": 1
      },
      {
        "path": "src/grid.py",
        "line": 1
      },
      {
        "path": "src/utils.py",
        "line": 1
      },
      {
        "path": "src/files/README.txt",
        "line": 1
      }
    ]
  },
  "Processadores": {
    "summary": "STM32 firmware exercises covering hexadecimal seven-segment displays, multiplexed counting, direct GPIO access and an LCD date/time interface over UART.",
    "stack": [
      "C",
      "STM32",
      "HAL",
      "GPIO registers",
      "UART",
      "LCD / RTC"
    ],
    "flow": [
      "Initialize STM32",
      "Read switch or serial input",
      "Update counter / date fields",
      "Drive GPIO / LCD",
      "Repeat"
    ],
    "sections": [
      {
        "title": "T1 — single-digit display",
        "paragraphs": [
          "T1/Manuscrito.c maps a sixteen-entry hexadecimal segment table to GPIOA/GPIOB pins. WR_DISPLAY writes each segment through set/reset registers, and ER_DISPLAY blanks the display. A switch on PB6 selects continuous display or repeated short on/off cycles while a counter advances.",
          "This exercise connects binary masks to physical output pins and explores the effect of software timing on display behavior. It uses HAL for startup and delays, while segment writes and switch reads access peripheral registers directly."
        ]
      },
      {
        "title": "T1 — multiplexed three-digit counter",
        "paragraphs": [
          "T1/Montagem.c shares segment lines between three digit enables. It decomposes k into k/256, (k/16)%16 and k%16, so the displayed value is hexadecimal from 000 to FFF. A switch selects incrementing or decrementing; each digit is enabled briefly inside the refresh loop.",
          "The file uses a different GPIO mapping from Manuscrito.c. Those two sources represent separate circuit configurations and each defines its own main; they should be built as independent exercises."
        ]
      },
      {
        "title": "T2 — LCD and date/time input",
        "paragraphs": [
          "T2/main.c implements a four-bit LCD interface using GPIO writes and enable pulses. Helpers initialize the display, send commands/characters, move the cursor and print strings. __io_putchar routes printf either to the LCD or USART2.",
          "The application initializes RTC state, prompts for two serial digits per date/time field and displays the entered values on the LCD. In the reviewed loop those inputs update local RTC_TimeTypeDef/RTC_DateTypeDef structures and the display; there is no matching loop readback that advances the displayed clock from the RTC peripheral."
        ]
      },
      {
        "title": "What the exercises demonstrate",
        "paragraphs": [
          "The collection focuses on microcontroller peripherals and firmware-to-circuit integration: bit masking, digit multiplexing, input polling, ASCII conversion, LCD bus sequencing, HAL initialization and serial interaction. It does not implement a processor instruction set, pipeline or CPU simulator."
        ]
      }
    ],
    "run": "Create matching STM32CubeIDE projects for each main source with the required generated main.h, HAL support, startup files and pin configuration. Compile one exercise at a time, flash the board and reproduce its exact wiring. For T2, connect a serial terminal using the UART parameters defined by that source and enter each prompted field as two digits.",
    "limitations": [
      "The ZIP contains application C files, not a complete standalone STM32 build with generated headers and HAL sources.",
      "Manuscrito.c checks the segment-table index after accessing it, and Montagem.c has boundary logic that skips the stable zero state at wraparound.",
      "T2 should be described as an entered date/time display prototype; continuous RTC synchronization and field validation need additional implementation.",
      "Blocking delays and polling are used throughout; refresh timing and switch behavior depend on the hardware setup."
    ],
    "reviewed": true,
    "sourceFiles": [
      {
        "path": "T1/Manuscrito.c",
        "line": 1
      },
      {
        "path": "T1/Montagem.c",
        "line": 1
      },
      {
        "path": "T2/main.c",
        "line": 1
      }
    ]
  },
  "Laboratorio-de-Processadores": {
    "summary": "STM32 laboratory collection progressing from GPIO and seven-segment displays to LCD control, analog measurement and a final weight-based item counter.",
    "stack": [
      "C",
      "STM32 / HAL",
      "ADC",
      "UART",
      "GPIO",
      "LCD",
      "Peripheral integration"
    ],
    "flow": [
      "GPIO experiments",
      "Display multiplexing",
      "LCD + controls",
      "Analog conversion",
      "Weight calibration",
      "Item-count display"
    ],
    "sections": [
      {
        "title": "T1 and T2 — digital inputs and displays",
        "paragraphs": [
          "T1 contains five exercises exploring seven-segment lookup tables, button-driven counting, direction changes, pulsed display timing and button-duration/count experiments. The programs combine GPIO register reads/writes with HAL delays.",
          "T2 adds multiplexed two-digit output. EXERCICIO 2A shows a hexadecimal counter from 00 to FF; EXERCICIO 2BC uses a decimal 00–99 counter, increment/decrement buttons and a simple state machine intended to wait for button release. Pressing both controls requests a reset."
        ]
      },
      {
        "title": "T3 and T4 — LCD, scheduling outputs and temperature",
        "paragraphs": [
          "T3 builds a four-bit LCD driver with cursor positioning, custom characters, strings and backlight control. ADC ranges identify buttons used to edit displayed clock fields and timing settings. Two relay outputs are controlled by time comparisons, including a fixed evening interval for one relay and an editable interval for the other.",
          "The T3 clock advances through software updates and delays rather than a precision timebase. T4 reads an ADC channel and computes tempC = 0.0806 × reading, displaying the result on the LCD roughly every 200 ms. A Fahrenheit conversion is present only as commented code."
        ]
      },
      {
        "title": "T5 — access-control exercise in progress",
        "paragraphs": [
          "T5 contains an attempted card/password state machine with LCD/UART prompts, RTC reads and calls to open/close a servo-controlled door after a delay. It records an access-control design direction, but the supplied file references helpers/state not fully supplied and has inconsistent password-branch logic. It is an incomplete exercise, not a verified access-control product."
        ]
      },
      {
        "title": "Final project — counting items by weight",
        "paragraphs": [
          "TF/main.c combines a 12-bit ADC, LCD and 115200-baud USART2. After a serial confirmation it captures a reference item’s ADC reading and calculates peso1 = 0.0122100122 × reading. A second confirmation starts repeated measurement of total weight using the same scale factor.",
          "The program estimates item count with integer qtd = peso2 / peso1 and displays weight and count on the LCD while reporting values over serial. Measurements update approximately every 500 ms. __io_putchar selects LCD or serial output, reusing the hand-written LCD helpers from the preceding exercises. This final project ties analog conversion, calibration and user feedback together."
        ]
      }
    ],
    "run": "Build each exercise separately inside a matching STM32CubeIDE project with the generated board support and correct wiring. For the final project, connect the ADC measurement signal to the configured ADC channel, wire the four-bit LCD and open USART2 at 115200 baud. Present one reference object for the first measurement, confirm over serial, then add identical objects for the count estimate.",
    "limitations": [
      "The archive supplies application source snapshots rather than complete CubeIDE projects and board schematics.",
      "The final counter assumes identical objects, a linear fixed calibration and a nonzero reference weight. It does not implement tare, averaging or protection against division by zero.",
      "Several introductory exercises retain indexing or input-state issues; T5 is incomplete. These are distinct learning stages, not features of the final weight counter.",
      "ADC calibration, analog signal conditioning and real measurement accuracy depend on the circuit and were not measured in this source review."
    ],
    "reviewed": true,
    "sourceFiles": [
      {
        "path": "T1/EXERCICIO 1A.c",
        "line": 1
      },
      {
        "path": "T2/EXERCICIO 2A.c",
        "line": 1
      },
      {
        "path": "T2/EXERCICIO 2BC.c",
        "line": 1
      },
      {
        "path": "T3/EXERCICIO 3.c",
        "line": 1
      },
      {
        "path": "T4/EXERCICIO 4.c",
        "line": 1
      },
      {
        "path": "T5/EXERCICIO 5.c",
        "line": 1
      },
      {
        "path": "TF/main.c",
        "line": 1
      }
    ]
  },
  "Least-Slack-Time-first": {
    "summary": "C++ simulator of Least Slack Time scheduling for periodic tasks, producing a CPU timeline, deadline-overrun markers and context-switch/preemption counts.",
    "stack": [
      "C++",
      "Real-time systems",
      "LST / LLF",
      "Periodic tasks",
      "Scheduling simulation"
    ],
    "flow": [
      "Read task set",
      "Release periodic jobs",
      "Calculate slack",
      "Select minimum",
      "Execute one time unit",
      "Print timeline + counts"
    ],
    "sections": [
      {
        "title": "Task model and inputs",
        "paragraphs": [
          "Each task stores a letter, computation time, period, relative deadline, remaining execution and current release time. A case begins with the number of tasks and simulation horizon, followed by one computation/period/deadline triple per task. The input loop ends on 0 0.",
          "Tasks are labeled A through Z. The code accepts one to 26 tasks and checks computation, period and deadline values against 1–2048. All tasks initially release at time zero; each period boundary resets that task’s remaining computation and release time."
        ]
      },
      {
        "title": "Scheduling algorithm",
        "paragraphs": [
          "Slack is computed as release_time + relative_deadline − current_time − remaining_computation. At every simulated time unit, the program scans unfinished tasks and selects the smallest slack. A strict less-than comparison preserves the earlier task in vector order when slack values tie.",
          "The selected task consumes one unit of computation. A dot represents an idle CPU. Uppercase letters indicate execution before the job’s absolute deadline; lowercase indicates execution at or after it. Recomputing priorities each unit makes it possible for the chosen task to change before it has finished."
        ]
      },
      {
        "title": "Outputs and implementation versions",
        "paragraphs": [
          "lst.cpp builds a timeline string and reports context-switch and preemption counters. It keeps pointers to the previous and next task and includes logic for idle transitions and new periods. The loop also evaluates one extra boundary instant, although it suppresses that final timeline character.",
          "lst_v1.cpp retains an earlier counting approach. The two files are alternative implementations, each with its own main function. The project makes dynamic priority scheduling visible as text and is separate from the UCX/OS kernel scheduler in Sistemas-Embarcados."
        ]
      }
    ],
    "run": "Compile one version and provide cases on standard input:\n\ng++ -std=c++11 lst.cpp -o lst\n./lst\n\nExample input (two tasks, twelve time units):\n2 12\n1 4 4\n2 6 6\n0 0\n\nThe output is a twelve-character CPU timeline followed by the counters. Change computation, period and deadline independently to explore contention and late execution.",
    "limitations": [
      "This is a discrete single-CPU simulation with zero modeled execution overhead, not an operating-system scheduler.",
      "A new period overwrites the previous job’s remaining budget, so overlapping unfinished jobs of the same task are not queued.",
      "The extra boundary iteration and custom idle/period counting rules mean the counters should be checked against a defined reference before treating them as formal scheduling metrics.",
      "Some invalid task-field checks break only the input loop; malformed or incomplete input is not comprehensively handled."
    ],
    "reviewed": true,
    "sourceFiles": [
      {
        "path": "lst.cpp",
        "line": 1
      },
      {
        "path": "lst_v1.cpp",
        "line": 1
      }
    ]
  },
  "Sistema-de-Apostas": {
    "summary": "Educational lottery-style web backend with bet registration, random number selection, draw settlement, simulated prize distribution and SQL Server persistence.",
    "stack": [
      "Python",
      "Flask",
      "JavaScript",
      "SQL Server",
      "pyodbc",
      "JSON API"
    ],
    "flow": [
      "Select five numbers",
      "Register bet",
      "Check duplicates",
      "Draw + extra numbers",
      "Settle winners",
      "Persist + report"
    ],
    "sections": [
      {
        "title": "User workflow and API",
        "paragraphs": [
          "The application models bets containing a name, CPF, five selected numbers and a sequential registration number starting at 1000. script.js builds a 1–50 number selector and a “surpresinha” action that picks five distinct random numbers. Client validation checks a name pattern, eleven CPF digits and selection count.",
          "Flask exposes POST /registrar_aposta, GET /listar_apostas and GET /realizar_sorteio. Registration rejects a duplicate with the same name, CPF and number set. Listing serializes the current in-memory Aposta objects as JSON, and the draw route returns a formatted settlement message."
        ]
      },
      {
        "title": "Drawing and settlement",
        "paragraphs": [
          "Sorteio starts with five distinct numbers from 1 to 50 and checks whether any bet’s five numbers are all contained in the draw. If no winner exists, it adds unused random numbers and repeats up to the coded round limit. It can therefore produce a growing drawn set rather than independent five-number redraws.",
          "Settlement reports drawn numbers, extra rounds, winners sorted by name and number-popularity counts. A fixed simulated prize of R$10,000,000 is divided equally between winning bets. Finishing settlement clears the in-memory bet list and resets registration numbering for the next round."
        ]
      },
      {
        "title": "Architecture and persistence",
        "paragraphs": [
          "apostas.py owns the bet entity and shared session list. sorteio.py implements drawing, reporting and prize arithmetic. main.py coordinates Flask routes. servicoBD.py sends parameterized INSERT statements through pyodbc to Aposta and Sorteio tables in a SQL Server database.",
          "Database inserts preserve submitted bets and draw summaries, but the list/draw routes use the process’s in-memory list, not SELECT queries that restore prior records. Reloading the root route also calls iniciar_apostas, clearing that list. This distinction matters when explaining persistence."
        ]
      }
    ],
    "run": "Install Flask and pyodbc, configure a reachable SQL Server instance and create the expected ITAcademyDell database with compatible Aposta and Sorteio tables. Update the connection configuration in servicoBD.py.\n\npython -m pip install flask pyodbc\npython main.py\n\nThe archive lists index.html, script.js and style.css at its root, but Flask uses its default templates/static directories. Place the HTML in templates and the browser assets in static with matching URL references, or configure Flask to use the supplied layout before opening the root route.",
    "limitations": [
      "The archive contains index.html at its root; render_template expects it under templates unless a different template folder is configured.",
      "Client checks are not duplicated fully on the server: number count/range/uniqueness and CPF semantics need server-side validation.",
      "SQL errors are not handled around route inserts; connection failure is not a working persistence fallback.",
      "The draw loop has an end-of-round boundary inconsistency, and the shared in-memory session is not isolated per browser user. No payment processing is implemented."
    ],
    "reviewed": true,
    "sourceFiles": [
      {
        "path": "main.py",
        "line": 1
      },
      {
        "path": "apostas.py",
        "line": 1
      },
      {
        "path": "sorteio.py",
        "line": 1
      },
      {
        "path": "servicoBD.py",
        "line": 1
      },
      {
        "path": "script.js",
        "line": 1
      },
      {
        "path": "README.md",
        "line": 1
      }
    ]
  },
  "TF_Redes": {
    "summary": "Python token-ring messaging experiment over UDP with unicast, broadcast, CRC32 checking, ACK/NAK responses, retransmission and token-loss recovery.",
    "stack": [
      "Python",
      "UDP sockets",
      "Threads",
      "CRC32",
      "Token ring",
      "Queues"
    ],
    "flow": [
      "Queue message",
      "Receive token",
      "Send to next node",
      "Validate CRC at destination",
      "Return ACK / NAK",
      "Release token or retry"
    ],
    "sections": [
      {
        "title": "Network model and configuration",
        "paragraphs": [
          "Each Node binds a UDP socket and forwards traffic to one configured next host, forming a logical ring. config.txt supplies the next host:port, local nickname, processing wait time and whether this node originates the token. The listening port is separately fixed by DEFAULT_PORT, currently 1234.",
          "A token is the byte string “1000”. A node with a pending message uses its token opportunity to transmit; a node with no message forwards the token. A bounded queue stores up to ten outgoing messages. The terminal menu supports unicast, broadcast to TODOS, manual token insertion and exit."
        ]
      },
      {
        "title": "Frame format and error handling",
        "paragraphs": [
          "A message is encoded as code;source:destination:reply:crc:data. The originating node calculates CRC32 over the text. A destination recomputes it and marks ACK on a match or NAK otherwise, then forwards the frame around the ring. Intermediate nodes relay frames not addressed to themselves.",
          "When its own frame returns, the source removes an acknowledged message and forwards the token. A NAK restores the CRC and retransmits. A frame returning without a destination acknowledgement is reported as an unknown machine. Broadcast completes after one circulation. To exercise error handling, send_message has a 10% probability of replacing the CRC with zero."
        ]
      },
      {
        "title": "Concurrency and token recovery",
        "paragraphs": [
          "A receive thread waits for datagrams and spawns message-processing threads. A separate timeout thread on the origin node monitors token progress and regenerates a token after approximately fifty seconds without progress. The origin also rejects tokens returning in less than twelve seconds to reduce unwanted fast duplicates.",
          "The project illustrates application-level medium-access coordination, integrity checks and retransmission on top of connectionless UDP. CRC detects corruption; it does not encrypt or authenticate a sender."
        ]
      }
    ],
    "run": "Use Python 3; the program relies on the standard library. Configure a ring of reachable hosts or containers, setting each next-host address and listening port consistently. Select one origin node and start the client on every node:\n\npython client.py\n\nFor several nodes on one machine, the current fixed local port must be made distinct per instance. The provided next-hop example uses port 1235 while the source listens on 1234, so configuration must be aligned before messaging works.",
    "limitations": [
      "Frames use unescaped semicolon/colon separators, so arbitrary payloads containing those separators are not parsed robustly.",
      "The fixed twelve-second minimum token interval can reject a legitimate token in a faster ring.",
      "Thread-per-message processing and shared node state have no explicit synchronization or graceful socket shutdown.",
      "The archive does not include a runnable multi-node deployment configuration or a formal protocol test suite."
    ],
    "reviewed": true,
    "sourceFiles": [
      {
        "path": "client.py",
        "line": 1
      },
      {
        "path": "config.txt",
        "line": 1
      }
    ]
  },
  "Tabela-do-Brasileirao-2021": {
    "summary": "Object-oriented C++ application that loads Brazilian league clubs, stadiums and fixtures from files and prints match listings, standings and games per stadium.",
    "stack": [
      "C++",
      "Object-oriented design",
      "CSV / TXT parsing",
      "STL vectors",
      "Operator overloading"
    ],
    "flow": [
      "Load clubs",
      "Load stadiums",
      "Resolve match references",
      "Accumulate team results",
      "Sort standings",
      "Print reports"
    ],
    "sections": [
      {
        "title": "Domain model and data loading",
        "paragraphs": [
          "Clube stores a club’s abbreviation, names, city and state; Estadio stores venue details; DiaEHora models date and time. Jogo connects the home and away clubs, score and venue. Equipe holds a club’s accumulated competition statistics, while Aplicacao coordinates the collections.",
          "The active main.cpp loads 2021-clubes.csv, 2021-estadios.csv and 2021-jogos.csv using semicolon-separated fields. It resolves club abbreviations and stadium codes into object pointers. Alternative TXT readers and text datasets are also supplied; appTXT.cpp is commented out."
        ]
      },
      {
        "title": "Classification and reports",
        "paragraphs": [
          "For each played match, calculaClassificacao sends the home and away goals to the corresponding Equipe objects. registraPartida awards three points for a win, one for a draw and zero for a defeat, and updates result/goal counters. Standings sorting uses an overloaded comparison by points, wins, goal difference and goals scored.",
          "The terminal prints club records, stadium records, fixtures, a formatted table with points and performance statistics, and a count of played matches per stadium. Missing match information is represented using sentinel values such as −1 or a null stadium reference."
        ]
      },
      {
        "title": "Programming concepts",
        "paragraphs": [
          "The project practices splitting domain entities into headers/implementations, encapsulation, vectors of object pointers, file parsing, overloaded stream operators and formatted reports using stringstream/iomanip. Club identity is separate from season statistics so the same club reference can be shared by fixtures and its Equipe record.",
          "This is a local reporting program using bundled season files. It does not fetch current match results or provide a live web standings service."
        ]
      }
    ],
    "run": "Compile the C++ sources and run from the repository root so the supplied data files resolve correctly:\n\ng++ -std=gnu++11 main.cpp Aplicacao.cpp Clube.cpp DiaEHora.cpp Equipe.cpp Estadio.cpp Jogo.cpp -o brasileirao\n./brasileirao\n\nThe command uses the GNU dialect because the implementation contains a variable-length array extension. The report reflects the bundled dataset’s recorded fixtures and results.",
    "limitations": [
      "Equipe::registraPartida replaces goal difference with the latest match difference and computes utilization before incrementing the game count; those statistics need correction before claiming an accurate table.",
      "Classification reset skips the last team, and some loops use fixed dataset limits rather than actual vector sizes.",
      "The chronological sort accesses i+1 without a final-boundary guard; file parsing and missing references also require stronger validation.",
      "The application clears pointer vectors without deleting their owned objects. This source snapshot should be presented as an academic implementation, with report correctness still requiring fixes."
    ],
    "reviewed": true,
    "sourceFiles": [
      {
        "path": "main.cpp",
        "line": 1
      },
      {
        "path": "Aplicacao.hpp",
        "line": 1
      },
      {
        "path": "Aplicacao.cpp",
        "line": 1
      },
      {
        "path": "Equipe.cpp",
        "line": 1
      },
      {
        "path": "Jogo.hpp",
        "line": 1
      },
      {
        "path": "Clube.hpp",
        "line": 1
      },
      {
        "path": "Estadio.hpp",
        "line": 1
      },
      {
        "path": "DiaEHora.hpp",
        "line": 1
      }
    ]
  },
  "PFE-SM4-Fault-Injection": {
    "summary": "Python lab implementing AES-128, SM4 and differential fault-analysis experiments, with ciphertext-based key recovery, interactive lessons and MATLAB data export.",
    "stack": [
      "Python",
      "AES-128",
      "SM4",
      "Differential fault analysis",
      "Tkinter",
      "MATLAB"
    ],
    "flow": [
      "Encrypt reference block",
      "Simulate controlled fault",
      "Compare ciphertexts",
      "Filter subkey candidates",
      "Reverse key schedule",
      "Verify recovered key"
    ],
    "sections": [
      {
        "title": "Purpose and cipher implementations",
        "paragraphs": [
          "The project studies how controlled faults reveal information about encryption keys. It combines didactic cipher implementations, simulated fault injection and observation-based recovery in a terminal and Tkinter interface. The README identifies it as a Polytech Montpellier final-year project in collaboration with STMicroelectronics.",
          "aes.py represents the AES state as bytes and implements key expansion, substitution, row shifting, column mixing, key addition and inverse transformations. sm4.py uses four big-endian 32-bit words, an S-box, separate data/key linear maps and 32 round keys. SM4 decryption reverses the key order. Both cipher paths expose optional observer hooks so experiment modules can record or alter specific execution stages without maintaining a second cipher implementation."
        ]
      },
      {
        "title": "AES differential fault analysis",
        "paragraphs": [
          "piret.py attaches an observer to the real AES encryption function and injects a byte XOR before MixColumns in round 8 or 9. The combined lesson uses round 9, which constrains a four-byte group of K10 per target column. key_candidates tests inverse-S-box differences against possible MixColumns fault patterns; successive observations intersect the surviving tuples.",
          "After every group becomes unique, reverse_key_schedule reconstructs the original key and re-encryption verifies it. giraud.py supplies a different model: a single-bit fault before the final nonlinear layer. Its candidate filter checks whether the inverse-S-box difference has Hamming weight one, or equals the injected mask when the optional known-bit setting is enabled."
        ]
      },
      {
        "title": "SM4 multi-round key recovery",
        "paragraphs": [
          "The SM4 fault model alters an S-box input byte. The recovery path inverts the data linear map, tests byte candidates and intersects observations. recover_sm4_master_key targets rounds 31, 30, 29 and 28 in that order. peel_sm4 undoes only later rounds whose keys have already been recovered; the resulting view makes the preceding target round accessible to the same differential method.",
          "Four recovered consecutive subkeys allow reverse_sm4 to reconstruct the master key. The solver receives correct/faulty ciphertext observations through an oracle, while the simulator retains the target key. Ambiguous candidates stop recovery rather than selecting an arbitrary key. The Giraud-inspired SM4 option can hide the exact single-bit position from the candidate filter. Last-round-only observations still recover only rk31, not the full key."
        ]
      },
      {
        "title": "Interface, data analysis and validation assets",
        "paragraphs": [
          "run.py combines traced encryption, faulty/correct comparisons, candidate convergence and recovery verification. gui.py builds lessons from the same cipher and attack functions, with previous/next navigation, a slider, automatic playback and exported JSON reports. Its computation worker is separated from Tkinter UI polling.",
          "export_matlab.py produces a seeded campaign, CSV tables and hashes for reproducibility; analyze_dfa.m creates propagation and convergence figures. The export distinguishes 32-bit AES candidate quartets from 8-bit SM4 byte candidate sets, so those counts are not interchangeable security measurements.",
          "The supplied tests cover known vectors, cipher/experiment separation, candidate filtering, schedule reversal and ambiguity handling. test_sm4_full_recovery precomputes an opaque faulty-output oracle and blocks access to sm4.key_expansion while the solver runs. These tests were inspected as evidence of intended coverage; they were not executed during this portfolio update."
        ]
      }
    ],
    "run": "Use Python 3.9+ with Tkinter for the GUI. The lessons use the Python standard library. Run from the repository root:\n\npython src/run.py\npython src/gui.py\npython src/giraud.py --algorithm sm4\n\nUse --step for terminal pauses and --known-bit for the stronger controlled-bit assumption. Inputs are exactly sixteen bytes represented as 32 hexadecimal digits. MATLAB analysis requires MATLAB and the exported dataset.",
    "limitations": [
      "Faults are injected in software with precise stage access. These experiments do not demonstrate that physical voltage or clock glitches reproduce the same fault model.",
      "Full SM4 recovery assumes access to controlled faults in each of the final four rounds.",
      "The cipher interfaces operate on raw single blocks without message padding or authenticated encryption; their internal-state exposure is intended for learning.",
      "The MATLAB campaign has an explicitly narrower rk31 target for SM4 than the full master-key recovery lesson."
    ],
    "reviewed": true,
    "sourceFiles": [
      {
        "path": "src/aes.py",
        "line": 1
      },
      {
        "path": "src/sm4.py",
        "line": 1
      },
      {
        "path": "src/piret.py",
        "line": 1
      },
      {
        "path": "src/giraud.py",
        "line": 1
      },
      {
        "path": "src/run.py",
        "line": 1
      },
      {
        "path": "src/gui.py",
        "line": 1
      },
      {
        "path": "src/export_matlab.py",
        "line": 1
      },
      {
        "path": "tests/test_sm4_full_recovery.py",
        "line": 1
      }
    ]
  }
};
