#!/usr/bin/env bash
# Build engine/reader/tailwind.css (cần Node). Không phải chạy khi deploy, file CSS đã được commit.
set -euo pipefail
cd "$(dirname "$0")"
npx --yes tailwindcss@3.4.17 -c tailwind.config.js -i input.css -o ../../engine/reader/tailwind.css --minify
# Tailwind tự điền màu vòng focus mặc định bằng một giá trị rgba cố định; đổi sang token để CSS build ra không còn màu viết cứng.
sed -i 's/rgba(147,197,253,\.5)/oklch(var(--c-blue-500) \/ .5)/g' ../../engine/reader/tailwind.css
