# GuitarTab AI

**開源的音訊／MIDI 轉吉他譜工具，支援多國語系介面。**

GuitarTab AI 可以把吉他錄音或 MIDI 檔轉成容易閱讀的 ASCII 吉他譜與結構化 JSON。它是一個透明、可由社群共同改進的方案，用來取代封閉式、需要付費或加入粉絲團才能取得譜子的服務。

> **請尊重創作者與著作權。** 只能處理你擁有、已獲得授權，或依法可以轉譯的音訊。本專案不會繞過付費牆、粉絲團門檻、DRM、登入限制或其他存取控制。自動產生的譜子只是輔助參考，不能替代原創作品、授權或正式出版的樂譜。

[English](README.md) · 简体中文

## 為什麼做這個專案

很多吉他教學或 Cover 影片沒有附上譜子，有些創作者還要求加入粉絲團、會員或付費下載。GuitarTab AI 希望提供一個開源、本地運作的實驗工具，讓使用者分析自己已經能合法取得的音訊，並作為學習參考。

第一版著重可靠的本地流程：

1. 讀取音訊檔或 MIDI 檔。
2. 音訊部分使用 [Spotify Basic Pitch](https://github.com/spotify/basic-pitch) 偵測音符。
3. 用啟發式 beam search 把音符配置到吉他弦與品格。
4. 輸出 ASCII 吉他譜與 JSON。
5. 支援 English、繁體中文、简体中文、日本語介面切換。

## 功能

- 🎸 標準調弦、Drop D、降半音、Drop C、DADGAD、Open G。
- 🎵 支援音訊輸入（Basic Pitch）與 MIDI 輸入。
- 📄 輸出 `.tab.txt` 文字譜與 `.tab.json` 結構化資料。
- 🖥️ 提供命令列介面與內建 Tkinter 圖形介面。
- 🌍 多語系：英文、繁體中文、简体中文、日文。
- 🧪 內建 demo，不需下載模型也能測試轉譜流程。
- 🔌 模組化設計：轉譜、MIDI 讀取、指法配置、渲染與語系各自獨立。

## 快速開始

### 1. 安裝

音訊轉譜的 ML 套件建議使用 Python **3.10–3.12**。MIDI 轉譜核心在相依套件可用時，也可在較新的 Python 上執行。

```bash
git clone https://github.com/bux74192-lang/guitartab-ai.git
cd guitartab-ai

python -m venv .venv

# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -e ".[transcribe,dev]"
```

如果只需要 MIDI 轉吉他譜與測試，可安裝較小的核心相依套件：

```bash
pip install -e ".[dev]"
```

### 2. 執行內建示範

```bash
guitartab-ai --demo --lang zh-TW
```

示範會產生 `output/demo.tab.txt` 與 `output/demo.tab.json`。

### 3. 轉換檔案

```bash
# 音訊：需要安裝 [transcribe] 額外套件
guitartab-ai my_guitar_cover.mp3 --lang zh-TW --tuning standard

# MIDI：不需要 ML 模型
guitartab-ai my_song.mid --tuning drop-d

# 指定輸出資料夾與格式
guitartab-ai solo.wav -o ./tabs --format all

# 啟動圖形介面
guitartab-ai-gui
```

常用選項：

```bash
guitartab-ai --help
guitartab-ai solo.wav --onset-threshold 0.4 --frame-threshold 0.25
guitartab-ai song.mid --track 0 --max-fret 22
```

## 運作方式

```text
音訊檔
  │
  ▼
Spotify Basic Pitch ──► 音符事件（開始、結束、音高、力度）
  │
  ▼
MIDI 檔 ─────────────► 同樣的音符事件模型
  │
  ▼
音高配置 + 起音分組
  │
  ▼
弦／品格配置 beam search
  │
  ├──► ASCII 吉他譜（.tab.txt）
  └──► 結構化資料（.tab.json）
```

指法演算法會優先考慮：

- 和弦使用不同弦，且指法可演奏；
- 品格跨度與弦跨度不要太大；
- 在合理情況下使用空弦；
- 手部位置移動平滑；
- 重複位置的移動成本較低。

這是實用的啟發式演算法，不是專業製譜或完整指法模型。

## 目前限制

- Basic Pitch 最適合清楚、以單一吉他為主的錄音。
- 和弦、失真、鼓、人聲、殘響與多樂器可能造成多偵測或漏偵測。
- 目前 ASCII 渲染以音符起音事件為主，尚未做小節量化。
- 尚未支援 Guitar Pro、MusicXML、PDF，或把生成指法匯出成 MIDI。
- 尚未細緻處理滑音、推弦、捶弦、勾弦、顫音、悶音與掃弦方向。
- 第一版不內建影片／音訊 URL 擷取，避免協助繞過平台存取限制；請只處理有權使用的檔案。

## Roadmap

- [ ] MusicXML 與 Guitar Pro 相容匯出。
- [ ] 依 MIDI tempo 與拍號進行小節量化。
- [ ] 更好的和弦辨識與掃弦方向。
- [ ] 捶弦、勾弦、滑音、推弦、顫音、悶音等技巧。
- [ ] 可選的本地音訊／影片 URL 匯入，並要求使用者確認權限。
- [ ] 瀏覽器擴充功能或本地網頁介面。
- [ ] 更多調弦與 Capo 支援。
- [ ] 建立評估資料集與弦／品格配置基準。
- [ ] 更多語系翻譯。

## 貢獻

歡迎 Issue、Pull Request、翻譯、測試錄音與演算法實驗。提交修改前請閱讀 [CONTRIBUTING.md](CONTRIBUTING.md)。

新增語系：

1. 複製 `src/guitartab_ai/locales/en.json`。
2. 翻譯 value，JSON key 保持不變。
3. 在 `src/guitartab_ai/i18n.py` 的 `SUPPORTED_LANGUAGES` 加入語系代碼與原生名稱。
4. 必要時加入 README 語系連結。
5. 執行 `pytest`。

## 安全性

請依照 [SECURITY.md](SECURITY.md) 私下回報安全漏洞。

## 授權

採用 [MIT License](LICENSE)。

## 致謝

- [Spotify Basic Pitch](https://github.com/spotify/basic-pitch)：開源音訊轉 MIDI。
- [pretty_midi](https://github.com/craffel/pretty-midi)：MIDI 讀取。
- 吉他與開源音樂記譜社群。
