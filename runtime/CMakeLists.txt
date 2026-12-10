# UltraTiny portable runtime.
# - Inside ESP-IDF (ESP_PLATFORM set): registers an IDF component named "runtime".
# - Otherwise: builds static lib `utiny`, host CLI `utiny-host` and CTest tests.

set(UT_SRCS
    src/crc32.c
    src/mathx.c
    src/model.c
    src/forward.c
    src/alphabet.c
    src/console.c
    src/knowledge.c
    src/lexicon.c
    src/classifier.c)

# Deterministic float math: no FMA contraction, no fast-math, float literals.
set(UT_FLAGS -ffp-contract=off -fno-fast-math -fsingle-precision-constant)

if(ESP_PLATFORM)
    idf_component_register(SRCS ${UT_SRCS} INCLUDE_DIRS include)
    target_compile_options(${COMPONENT_LIB} PRIVATE ${UT_FLAGS})
    return()
endif()

cmake_minimum_required(VERSION 3.20)
project(utiny C)
set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release)
endif()

add_compile_options(-Wall -Wextra -Werror ${UT_FLAGS})

add_library(utiny STATIC ${UT_SRCS})
target_include_directories(utiny PUBLIC include)
target_link_libraries(utiny PUBLIC m)

add_executable(utiny-host host/utiny_host.c host/json.c)
target_include_directories(utiny-host PRIVATE host)
target_link_libraries(utiny-host PRIVATE utiny)

enable_testing()
set(FIXTURES ${CMAKE_CURRENT_SOURCE_DIR}/tests/fixtures)

add_executable(test_runtime tests/test_runtime.c host/json.c)
target_include_directories(test_runtime PRIVATE host)
target_link_libraries(test_runtime PRIVATE utiny)
add_test(NAME runtime COMMAND test_runtime ${FIXTURES})

add_executable(test_console_logic tests/test_console_logic.c)
target_link_libraries(test_console_logic PRIVATE utiny)
set(MODELS ${CMAKE_CURRENT_SOURCE_DIR}/../models)
add_test(NAME console_logic COMMAND test_console_logic ${FIXTURES} ${MODELS})

add_test(NAME parity_tiny
         COMMAND utiny-host --model ${FIXTURES}/tiny.utny --golden ${FIXTURES}/tiny_golden.json)

# Knowledge images (specs/006 + 008): UTNY v2 with <fn>, UTKI v1 lookup and rendering (C vs.
# Python). Every committed image with a cases file (models/<topic>.utki + <topic>_cases.tsv) is
# tested, so a new topic needs no change here (specs/008 SC-004).
add_executable(test_knowledge tests/test_knowledge.c host/json.c)
target_include_directories(test_knowledge PRIVATE host)
target_link_libraries(test_knowledge PRIVATE utiny)
add_test(NAME knowledge_mini
         COMMAND test_knowledge ${FIXTURES}/kb_mini.utki ${FIXTURES}/kb_mini_cases.tsv)
file(GLOB KB_CASES ${MODELS}/*_cases.tsv)
foreach(cases ${KB_CASES})
    get_filename_component(topic ${cases} NAME)
    string(REPLACE "_cases.tsv" "" topic ${topic})
    add_test(NAME knowledge_${topic}
             COMMAND test_knowledge ${MODELS}/${topic}.utki ${cases})
    add_test(NAME kb_cases_${topic}
             COMMAND utiny-host --facts ${MODELS}/${topic}.utki --kb-cases ${cases})
endforeach()
# Question lexicon (specs/009): C vs. Python on the mini fixture and every committed
# models/<topic>_lexcases.tsv (normal and alignment-checked builds).
add_executable(test_lexicon tests/test_lexicon.c)
target_link_libraries(test_lexicon PRIVATE utiny)
add_test(NAME lexicon_mini
         COMMAND test_lexicon ${FIXTURES}/kb_mini.utki ${FIXTURES}/kb_mini_lexcases.tsv)
file(GLOB LEX_CASES ${MODELS}/*_lexcases.tsv)
foreach(cases ${LEX_CASES})
    get_filename_component(topic ${cases} NAME)
    string(REPLACE "_lexcases.tsv" "" topic ${topic})
    add_test(NAME lexicon_${topic} COMMAND test_lexicon ${MODELS}/${topic}.utki ${cases})
endforeach()
# Question paths (specs/009): console vs. Python reference (printed answer, margin bits) for the
# tiny v3 fixture and every committed models/<model>_qcases.tsv (image models/<topic>.utki, topic
# = model name up to the first "-").
add_test(NAME q_cases_tiny
         COMMAND utiny-host --model ${FIXTURES}/q_tiny.utny --facts ${MODELS}/chemie.utki
                 --q-cases ${FIXTURES}/q_tiny_qcases.tsv)
add_test(NAME q_cases_tiny_b
         COMMAND utiny-host --model ${FIXTURES}/q_tiny.utny --facts ${MODELS}/chemie.utki
                 --qc ${FIXTURES}/q_tiny.utqc --q-cases ${FIXTURES}/q_tiny_b_qcases.tsv)
file(GLOB Q_CASES ${MODELS}/*_qcases.tsv)
foreach(cases ${Q_CASES})
    get_filename_component(name ${cases} NAME)
    string(REPLACE "_qcases.tsv" "" name ${name})
    string(REGEX REPLACE "-.*" "" qtopic ${name})
    add_test(NAME q_cases_${name}
             COMMAND utiny-host --model ${MODELS}/${name}.utny --facts ${MODELS}/${qtopic}.utki
                     --q-cases ${cases})
endforeach()
# Hybrid models of a topic (spec 006 format v2, e.g. models/chemie-hybrid-s1234): golden vectors
# with the topic image models/<topic>.utki.
file(GLOB TOPIC_GOLDEN ${MODELS}/*-*_golden.json)
foreach(golden ${TOPIC_GOLDEN})
    get_filename_component(name ${golden} NAME)
    string(REPLACE "_golden.json" "" name ${name})
    string(REGEX REPLACE "-.*" "" gtopic ${name})
    add_test(NAME golden_${name}
             COMMAND utiny-host --model ${MODELS}/${name}.utny --facts ${MODELS}/${gtopic}.utki
                     --golden ${golden})
endforeach()
# Design B: models/<model>_bqcases.tsv runs with the classifier models/<model>.utqc.
file(GLOB QB_CASES ${MODELS}/*_bqcases.tsv)
foreach(cases ${QB_CASES})
    get_filename_component(name ${cases} NAME)
    string(REPLACE "_bqcases.tsv" "" name ${name})
    string(REGEX REPLACE "-.*" "" qtopic ${name})
    add_test(NAME qb_cases_${name}
             COMMAND utiny-host --model ${MODELS}/${name}.utny --facts ${MODELS}/${qtopic}.utki
                     --qc ${MODELS}/${name}.utqc --q-cases ${cases})
endforeach()
add_test(NAME parity_tiny_v2
         COMMAND utiny-host --model ${FIXTURES}/tiny_v2.utny --facts ${MODELS}/chemie.utki
                 --golden ${FIXTURES}/tiny_v2_golden.json)

# Word-access check (specs/005-nodemcu-port/contracts/runtime-image-access.md): a second build in
# which every ut_ld32 traps on an unaligned address, plus a lint against byte reads of the image.
option(UT_IMAGE_ACCESS_CHECK "Also build and test the runtime with alignment-checked image reads" ON)
if(UT_IMAGE_ACCESS_CHECK)
    add_library(utiny_checked STATIC ${UT_SRCS})
    target_include_directories(utiny_checked PUBLIC include)
    target_compile_definitions(utiny_checked PUBLIC UT_IMAGE_ACCESS_CHECK)
    target_link_libraries(utiny_checked PUBLIC m)

    add_executable(utiny-host-checked host/utiny_host.c host/json.c)
    target_include_directories(utiny-host-checked PRIVATE host)
    target_link_libraries(utiny-host-checked PRIVATE utiny_checked)

    add_executable(test_runtime_checked tests/test_runtime.c host/json.c)
    target_include_directories(test_runtime_checked PRIVATE host)
    target_link_libraries(test_runtime_checked PRIVATE utiny_checked)
    add_test(NAME runtime_checked COMMAND test_runtime_checked ${FIXTURES})
    add_executable(test_knowledge_checked tests/test_knowledge.c host/json.c)
    target_include_directories(test_knowledge_checked PRIVATE host)
    target_link_libraries(test_knowledge_checked PRIVATE utiny_checked)
    add_test(NAME knowledge_mini_checked
             COMMAND test_knowledge_checked ${FIXTURES}/kb_mini.utki ${FIXTURES}/kb_mini_cases.tsv)
    foreach(cases ${KB_CASES})
        get_filename_component(topic ${cases} NAME)
        string(REPLACE "_cases.tsv" "" topic ${topic})
        add_test(NAME knowledge_${topic}_checked
                 COMMAND test_knowledge_checked ${MODELS}/${topic}.utki ${cases})
    endforeach()
    add_executable(test_lexicon_checked tests/test_lexicon.c)
    target_link_libraries(test_lexicon_checked PRIVATE utiny_checked)
    add_test(NAME lexicon_mini_checked
             COMMAND test_lexicon_checked ${FIXTURES}/kb_mini.utki ${FIXTURES}/kb_mini_lexcases.tsv)
    foreach(cases ${LEX_CASES})
        get_filename_component(topic ${cases} NAME)
        string(REPLACE "_lexcases.tsv" "" topic ${topic})
        add_test(NAME lexicon_${topic}_checked
                 COMMAND test_lexicon_checked ${MODELS}/${topic}.utki ${cases})
    endforeach()
    add_test(NAME q_cases_tiny_b_checked
             COMMAND utiny-host-checked --model ${FIXTURES}/q_tiny.utny --facts ${MODELS}/chemie.utki
                     --qc ${FIXTURES}/q_tiny.utqc --q-cases ${FIXTURES}/q_tiny_b_qcases.tsv)
    add_test(NAME q_cases_tiny_checked
             COMMAND utiny-host-checked --model ${FIXTURES}/q_tiny.utny --facts ${MODELS}/chemie.utki
                     --q-cases ${FIXTURES}/q_tiny_qcases.tsv)
    add_test(NAME parity_tiny_v2_checked
             COMMAND utiny-host-checked --model ${FIXTURES}/tiny_v2.utny
                     --facts ${MODELS}/chemie.utki --golden ${FIXTURES}/tiny_v2_golden.json)
    add_test(NAME parity_tiny_checked
             COMMAND utiny-host-checked --model ${FIXTURES}/tiny.utny
                     --golden ${FIXTURES}/tiny_golden.json)
    add_test(NAME parity_starter_checked
             COMMAND utiny-host-checked --model ${MODELS}/starter.utny
                     --golden ${MODELS}/starter_golden.json)
    add_test(NAME parity_nodemcu_checked
             COMMAND utiny-host-checked --model ${MODELS}/nodemcu.utny
                     --golden ${MODELS}/nodemcu_golden.json)
endif()

# NodeMCU PoC model (specs/005-nodemcu-port): host parity with the committed golden file.
add_test(NAME parity_nodemcu
         COMMAND utiny-host --model ${MODELS}/nodemcu.utny --golden ${MODELS}/nodemcu_golden.json)

add_test(NAME image_access_lint
         COMMAND sh ${CMAKE_CURRENT_SOURCE_DIR}/tests/image_access_lint.sh
                 ${CMAKE_CURRENT_SOURCE_DIR}/src)

# Core lab (specs/011-kern-labor): lab-only kernels and candidate steps, not part of libutiny.
# lab_cores_*: C step of G/S/R vs. Python golden logits (bit-exact); lab_kernels: matvec/table
# checksums vs. the Python mirror of the same kernels (contracts/lab-image.md).
add_library(utlab STATIC lab/utlab_cores.c lab/utlab_kernels.c lab/utlab_bench.c)
target_include_directories(utlab PUBLIC lab PRIVATE src)
target_link_libraries(utlab PUBLIC utiny)
add_executable(utlab-host lab/host/utlab_host.c)
target_link_libraries(utlab-host PRIVATE utlab)
set(LAB_FIXTURES ${CMAKE_CURRENT_SOURCE_DIR}/lab/tests/fixtures)
foreach(core G S R)
    add_test(NAME lab_cores_${core}
             COMMAND utlab-host --image ${LAB_FIXTURES}/lab_${core}.utlb
                     --golden ${LAB_FIXTURES}/lab_${core}_golden.txt golden)
endforeach()
add_test(NAME lab_kernels
         COMMAND utlab-host --image ${LAB_FIXTURES}/lab_G.utlb
                 --expect ${LAB_FIXTURES}/lab_kernels_expected.txt kernels cores)
if(UT_IMAGE_ACCESS_CHECK)
    add_library(utlab_checked STATIC lab/utlab_cores.c lab/utlab_kernels.c lab/utlab_bench.c)
    target_include_directories(utlab_checked PUBLIC lab PRIVATE src)
    target_link_libraries(utlab_checked PUBLIC utiny_checked)
    add_executable(utlab-host-checked lab/host/utlab_host.c)
    target_link_libraries(utlab-host-checked PRIVATE utlab_checked)
    foreach(core G S R)
        add_test(NAME lab_cores_${core}_checked
                 COMMAND utlab-host-checked --image ${LAB_FIXTURES}/lab_${core}.utlb
                         --golden ${LAB_FIXTURES}/lab_${core}_golden.txt golden cores)
    endforeach()
endif()
