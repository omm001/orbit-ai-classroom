# Orbit AI Classroom

Orbit turns study notes into guided classes, quizzes and flashcards. It includes an animated teacher, voice playback, an interactive 3D concept map, a whiteboard and spaced repetition.

**[Download the free app](https://github.com/omm001/orbit-ai-classroom/raw/refs/heads/main/Orbit.html)** · **[Download the source ZIP](https://github.com/omm001/orbit-ai-classroom/archive/refs/heads/main.zip)**

Save `Orbit.html` to your device and open it in a modern browser. If you see HTML on GitHub, use **Download raw file**. On-device study needs no account, installation or API key. To generate new explanations from your notes, install the [optional local tutor](#add-the-optional-local-tutor).

## Choose a teaching language

Set **Teaching language** on the home screen or inside a lesson. Orbit remembers your choice in this browser. Switching languages preserves your topic, scores and review schedule.

| Language | Example | Preview |
| --- | --- | --- |
| English | Plants use sunlight to make food. | [Classroom](docs/english.png) |
| हिन्दी | पौधे सूर्य के प्रकाश से अपना भोजन बनाते हैं। | [कक्षा](docs/hindi.png) |
| Hinglish | Plants sunlight ki help se apna food banate hain. | [Classroom](docs/hinglish.png) |

The three built-in lessons have written versions in all three languages, including examples, quizzes and cards. Choose Hindi or Hinglish before using the water cycle sample to get that version. **Hinglish** uses Roman letters, Hindi sentence patterns and English subject terms.

With the local tutor, open **AI Teacher** to translate a topic from English notes into Hindi or Hinglish, or from Hindi into English. Select **Start teaching** or ask a question for a generated explanation. Instant notes preserve your source text. Standalone study uses your notes as written. Other languages such as Bengali, Marathi, Tamil, Telugu, Gujarati, Punjabi, Spanish and French depend on the connected model. The interface is primarily in English. Check translations, formulas and generated answers against your source.

![Orbit teaching a biology lesson in Hinglish](docs/hinglish.png)


## Take a class with the AI Teacher

Choose **AI Teacher** on the home screen and pick a lesson. To use new notes, choose **Create lesson** and select **Open in AI Teacher after creation**. You can also use the **AI Teacher** tab in any existing lesson.

1. With **Orbit AI** enabled, the teacher explains the current topic automatically. Select **View lesson text** to compare the explanation with your slide. **Make it simpler**, **Show an example** and the question field let you interrupt the class.
2. Choose **Listen** to hear a reply, or select **Read replies aloud** for subsequent explanations and checks. Narration uses the browser’s speech service and available voices. Hinglish prefers an Indian English voice. Pronunciation varies by device.
3. Select **Check my understanding**. A missed question brings up the lesson’s answer, a clue and a retry. Orbit AI adds feedback on your chosen answer. A correct answer marks the topic complete. Choose **Next topic** to continue, or select a topic directly from the plan.
4. After the final check, choose **See recap** to see your first-try score and revisit tricky topics. The full quiz keeps a separate score.

**On device** uses a text guide and passage lookup, with no language model. To enable generated teaching, use the local model below or connect a provider in Settings. With an external provider, select **Start teaching** to send the current slide. Follow-up requests can include the latest reply. Generated answers can contain errors. Keep your original notes handy.

The browser stores up to ten recent teacher turns per topic plus check results. Backups include this private progress. Offline class exports exclude teacher history. Editing a slide clears the teacher session for that topic.

## Try a lesson

1. Select **Create lesson → Use sample notes** to try the water cycle, or paste your own notes. You can also import TXT, Markdown, CSV, DOCX, PPTX and PDFs with selectable text.
2. Choose a level and lesson length, then select **Create lesson**. Try **Listen** for one slide or **Play class** for a narrated walkthrough. Voice availability depends on your browser and operating system.
3. Ask the **Tutor** for an explanation, choose **Coach** for a hint or start a **Group discussion**. In On device mode, responses draw on passages from your lesson. For generated explanations, enable a model below.
4. Rotate the **3D map** to jump between slides. Use **Board** to sketch connections, or **Project** to apply what you learned.
5. Take the **Quiz**. After an incorrect answer, select **Explain my mistake** to compare the expected answer with a passage from the lesson. Return to **Quiz** to continue. Retry missed questions and rate your recall in **Flashcards**. **Practice** lists cards due for review. **Progress** shows your scores and topics to revisit.

Use **Notes → Save offline class** to create a standalone lesson with its slides, quiz and cards. Treat it as private because its slides can include your original study material. To keep progress, chat, notebook entries and drawings too, save a backup.

Keep each file under 24 MB and the combined text within 120,000 characters per lesson. PDF import loads PDF.js from jsDelivr and needs internet access. Scan-only PDFs need text recognition first. Document imports extract text and may lose diagrams, equations and formatting.

## Add the optional local tutor

Use Python 3.12 and a recent C/C++ toolchain such as GCC and G++ with CMake. Installing `llama-cpp-python` may compile native code. Run the following commands from this project directory.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python get_model.py
python server.py
```

On Windows PowerShell, replace the activation line with `.\.venv\Scripts\Activate.ps1`. The downloader verifies the SHA-256 hashes of [Qwen2.5 1.5B Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) and both [Argos Translate](https://github.com/argosopentech/argospm-index) English/Hindi packs. The first download totals about 1.33 GB. Run the downloader again to resume Qwen or retry an interrupted language pack download. The local models use your computer's CPU and have no per-request API fee.

Open [http://127.0.0.1:3000/](http://127.0.0.1:3000/) and select **Settings → Teaching model → Orbit AI → Apply model** if needed. The standalone HTML file always opens independently of this server. Keep the default loopback address for personal use. The server has no login or access controls. Press `Ctrl+C` to stop it.

With Orbit AI selected, choose a **Teaching style** when creating a lesson.

| Style | How it works |
| --- | --- |
| **Instant notes** | Organizes your text in the browser and creates recall exercises. Useful for longer documents. |
| **AI lesson** | Uses local Qwen to write explanations, examples and quiz questions for up to four slides. Supply a topic or up to 5,500 characters of notes. A topic alone starts an AI lesson automatically. |

The CPU tutor handles one request at a time. A first reply can take a minute or two. If a lesson fails to finish, try two slides and a shorter excerpt. Verify generated explanations and quiz answers against your source material. When reviewing a mistake with Orbit AI, the model selects a relevant passage from your notes or lesson. The app displays that passage along with the answer from the quiz key.

## Privacy and backups

- **Local data.** The browser saves notes, drawings, chats and progress in local storage when available. Different browsers, the standalone file and the server may have separate libraries. If the app warns that saving has paused, back up that tab before reloading.
- **Moving your work.** Use **Settings → Save backup** to download a private JSON file. **Restore a backup** replaces the current library and progress. Save a copy first. The file picker accepts backups up to 24 MB.
- **Other providers.** In **Settings → Teaching model**, you can connect a supported provider with your own key or a compatible local service. Requests go directly from the browser to the selected provider and may include notes, questions and recent discussion. Charges and browser access restrictions may apply. Keys stay in memory for the session and are excluded from backups. Choose **Use on device** to disconnect.

Orbit is an independent implementation inspired by [OpenMAIC](https://github.com/THU-MAIC/OpenMAIC)'s interactive classroom.

Orbit's code and original lessons are available under the [MIT License](LICENSE). Third-party dependencies and model downloads retain their own licenses. The translation model credits are stored with the downloaded models.

## Browser tests

With the server running on port 3000, use a second terminal in the same virtual environment.

```sh
python -m pip install playwright python-docx python-pptx reportlab
python -m playwright install chromium
python tests/study.py
python tests/export_class.py
python tests/import_notes.py
python tests/tutor.py
python tests/teacher.py
python tests/teacher.py --ai
python tests/languages.py
```

The tutor test and the teacher test with `--ai` need Qwen. Browser tests use fresh profiles and synthetic notes. Set `CHROMIUM_PATH` to use an existing Chromium installation. When testing with the server, `/Orbit.html` always loads the standalone edition and `/` enables the optional tutor if it is installed.
