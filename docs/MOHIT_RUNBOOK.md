# Mohit ke liye: Windows par model evaluation chalana (coding nahi chahiye)

Time: pehli baar ~15 min setup + ~40-60 min chalna (computer on rakho). Key kisi file mein save nahi hoti.

## Ek baar ka setup
1. **Python install**: https://www.python.org/downloads/ -> "Download Python 3.12 (ya naya)". Installer mein sabse neeche **"Add python.exe to PATH" tick karo**, phir Install Now.
2. **Code download**: GitHub par apna repo kholo (mohitk518/innodata-visual-task-factory, login rakho) -> green **Code** button -> **Download ZIP**. ZIP par right-click -> **Extract All** (Desktop par).
3. Extract hue folder ke andar **scripts** folder mein jao. Khaali jagah par **Shift + right-click -> "Open PowerShell window here"** (ya folder ke upar address bar mein `powershell` likh ke Enter). Folder wo hona chahiye jisme `README.md` dikhta ho (scripts ke ek level upar).
4. Pehli baar ye ek line (permission sirf is window ke liye):
   `Set-ExecutionPolicy -Scope Process Bypass`

## Chalana
5. Ye command paste karo:
   `.\scripts\run_eval.ps1 -Model gemini:gemini-3.5-flash-lite`
6. Pehli baar environment banega. Phir poochega **"Paste your Gemini API key"**: key paste karo (screen par kuch nahi dikhega, normal hai) -> Enter.
7. Pehle ek chhota key-check chalta hai. Fail hua to message padh ke mujhe copy-paste kar do (key mat bhejna).
8. Fir ~340 requests jaate hain (15 diagrams x image + blind). Beech mein band ho jaye (limit/network) to **wahi command dobara chalao** - jahan ruka wahi se aage badhega.
9. Aakhir mein likh ke aayega: `DONE. Send this file to Claude...` -> `results_for_claude_gemini_gemini-3.5-flash-lite.zip`. Ye zip is chat mein attach karke bhej do. Is zip mein key nahi hoti.

## Kaunsa model
- **Pehla:** `gemini-3.5-flash-lite` - free tier mein roz ~500 requests, 15/minute (AI Studio ke Oct 2026 readings). Baaki free Flash models ki daily limit bahut kam ho sakti hai (3.8 Flash par 20/din dikhi), isliye ye chuna.
- **Dusra (comparison ke liye, doosre din ya baad mein):** `-Model gemini:gemini-3.1-flash-lite`.
- Apni asli limit check karo: AI Studio -> "Rate limits"/Usage. Agar RPM kam dikhe to command mein `-Rpm 3` jodo.
- Free tier mein prompts Google ke training mein use ho sakte hain - humare images synthetic hain, koi private data nahi.

## Problem aaye to
- `py is not recognized` -> Python install mein PATH tick nahi hua; dobara install karo.
- `running scripts is disabled` -> step 4 wali line dobara.
- `HTTP 429` -> daily/minute limit; kuch ghante baad wahi command dobara.
- Key galti se kahin paste ho gayi (chat, file, GitHub) -> AI Studio mein turant us key ko delete karke nayi banao.
