#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
"${CXX:-c++}" -std=c++11 -Wall -Wextra -Werror -pedantic -O2 test_control.cpp -o "$build/test_control"
"$build/test_control"
"${CXX:-c++}" -std=c++11 -Wall -Wextra -Werror -pedantic -O2 -I mock_arduino test_sketch.cpp -o "$build/test_main"
"$build/test_main"
"${CXX:-c++}" -std=c++11 -Wall -Wextra -Werror -pedantic -O2 -I mock_arduino -DTEST_CALIBRATION test_sketch.cpp -o "$build/test_calibration"
"$build/test_calibration"
echo "20 host checks passed; mock Arduino interfaces are not AVR compilation."
