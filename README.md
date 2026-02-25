# Seat Occupancy Detection on Jetson Nano (OpenCV)

USBカメラ + Jetson Nano 上で、背景差分とROI解析により座席の使用状況（Occupied / Empty）をリアルタイム推定するデモ実装。

---

## Overview
自習室・研究室・共有スペースなどで「どの席が空いているか」を低コストに把握することを目的に、機械学習を使わず古典的画像処理（背景差分 + 二値化 + ROI）で座席占有を判定します。
Jetson Nano（エッジデバイス）単体で処理が完結し、リアルタイム表示とログ保存が可能です。

---

## Features
- Jetson Nano（Ubuntu）上でリアルタイム動作
- ROI（座席領域）をGUIツールで作成し、JSONで管理
- 背景差分 → 二値化 → ROI内変化率で占有判定
- UI表示（赤/緑枠、占有数、比率表示）
- CSVログ保存（時刻・席ごとの判定/比率）
- オフライン評価（labels.csv）で精度確認（任意）

---

## Tech Stack

### Hardware
- Jetson Nano
- USBカメラ（UVC対応）
- HDMIモニタ／キーボード／マウス（デモ・デバッグ用）

### Software
- Ubuntu（Jetson Nano）
- Python 3.x（Jetson環境）
- OpenCV（cv2）
- NumPy
- JSON / CSV（ROI設定・ログ保存）

### Algorithms (Image Processing)
- グレースケール変換
- 背景差分（absdiff）
- 二値化（thresholding）
- ROI解析（座席領域ごとの変化画素割合）
- ノイズ抑制（Morphology：MORPH_OPEN など）

---

## Repository Structure (Recommended)

seat-occupancy-jetson/
├─ README.md
├─ requirements.txt
├─ data/
│  ├─ background/
│  │  └─ background.png
│  └─ roi/
│     ├─ roi_4seats.json
│     └─ roi_6seats.json
├─ out/
│  ├─ log.csv
│  └─ vis/
└─ src/
   ├─ save_background.py
   ├─ roi_tool.py
   ├─ realtime_seat_monitor.py
   ├─ offline_eval.py
   └─ show_all_correct.py

---

## Setup

### 1) Install
Jetson環境では opencv-python（pip版）が不整合を起こす場合があるため、OpenCVは基本的にOS側（apt）で導入することを推奨します。

例（必要に応じて）:
sudo apt update
sudo apt install -y python3-opencv
python3 -m pip install -r requirements.txt

requirements.txt（最小構成）:
numpy
pandas

---

## Quick Start (Real-time)

### 1) Capture Background Image
空席状態で背景画像を保存します（1回だけ）。
python3 src/save_background.py

出力:
- data/background/background.png

### 2) Create ROI JSON (4 seats / 6 seats)
背景画像に対して、マウスで座席領域（ROI）をドラッグして作成します。
python3 src/roi_tool.py

操作:
- Drag: ROIを描画
- Enter: その席を確定（S1→S2→…の順）
- u: 1つ戻す
- s: JSON保存
- q: 終了

出力例:
- data/roi/roi_4seats.json

### 3) Run Real-time Seat Monitor
python3 src/realtime_seat_monitor.py

Key:
- b: 背景の再取得（空席状態で押す）
- q: 終了

ログ:
- out/log.csv に時刻・席ごとの判定/比率が保存されます（設定でON/OFF可）。

---

## Offline Evaluation (Optional)

静止画データセットを用いて、labels.csv（正解ラベル）と比較評価します。

### labels.csv format
filename,S1,S2,S3,S4
img_0001.png,1,0,0,1
img_0002.png,0,0,0,0

### Run
python3 src/offline_eval.py
python3 src/show_all_correct.py

Outputs:
- out/predictions.csv
- out/vis/（予測結果の描画画像）
- out/all_correct_images/（全席一致画像を抽出）

---

## Parameters

主に調整するパラメータは以下です（src/realtime_seat_monitor.py）。

- DIFF_THRESHOLD
  背景差分の二値化しきい値（大きいほど鈍感、ノイズに強い）
- OCCUPANCY_THRESHOLD
  ROI内の変化画素割合しきい値（大きいほど「Occupied」判定が厳しい）

目安:
- 拾いすぎ（空席なのにOccupied）→ DIFF_THRESHOLD / OCCUPANCY_THRESHOLD を上げる
- 反応しない（着席なのにEmpty）→ DIFF_THRESHOLD / OCCUPANCY_THRESHOLD を下げる

---

## Notes / Limitations
- 照明変動、椅子位置ずれ、黒服×黒椅子などで誤判定が起きる場合があります
- 今後の改善案:
  - 真上視点カメラ（遮蔽物影響の低減）
  - エッジ特徴の併用
  - 席別しきい値（座席位置による差を補正）
  - ROIごとの背景更新（局所的な照明変動対策）

---

## Data / Log Handling (Privacy)
- `data/` 配下の画像・ROI関連データおよび `out/` 配下のログ/出力画像には、個人情報や個人を特定しうる情報が含まれる可能性があるため、Git にはアップロードしません。
- そのため、本リポジトリでは `data/` と `out/` を `.gitignore` に追加して管理対象外としています。

---

## Author
- Name: Keitatsu Suzuki
- Department: Information and Communication Engineering
