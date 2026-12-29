# Orbit AI Classroom

Orbit turns study notes into guided classes, quizzes and flashcards. It includes an animated teacher, voice playback, an interactive 3D concept map, a whiteboard and spaced repetition.

**[Download the free app (ZIP)](https://github.com/omm001/orbit-ai-classroom/raw/refs/heads/main/downloads/Orbit-Standalone.zip)** · **[Full project with AI setup (ZIP)](https://github.com/omm001/orbit-ai-classroom/archive/refs/heads/main.zip)**

Extract the ZIP and open `Orbit.html` in a modern browser. Choose **Teaching language → English, हिन्दी or Hinglish**. Select **AI Teacher** to try a guided class or **Create lesson** to add your notes.

| What you want | What to download |
| --- | --- |
| Study instantly with the built-in lessons, note-based slides, passage lookup, quizzes and flashcards | **Free app**. No account, installation or API key needed. |
| Have AI write lessons, translate your notes or answer new questions | **Full project with AI setup**. Run the [free local tutor](#add-the-optional-local-tutor) on your computer. No API key or subscription needed. |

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

### Start with one command

1. [Download the full project](https://github.com/omm001/orbit-ai-classroom/archive/refs/heads/main.zip) and extract it to a writable folder on your computer.
2. Install [64-bit Python 3.12](https://www.python.org/downloads/) with pip and venv. Windows x64 and Apple silicon Macs can use prebuilt CPU packages with CPython 3.12. For Linux and other platforms, install a C/C++ compiler and CMake. On Debian or Ubuntu, the relevant packages are `build-essential`, `cmake` and `python3-venv`.
3. Open a terminal in the folder containing `start.py`. Run the command for your system.

| Windows | macOS or Linux |
| --- | --- |
| `py -3.12 start.py` | `python3 start.py` |

Enter **y** to approve first-time setup. Orbit creates a private Python environment in `.orbit-venv`, downloads the models into `models` and opens the classroom in your browser. Keep the terminal open while studying. Use the same command to restart the teacher or resume interrupted setup. Use `--no-browser` to print the address without opening a tab or `--port 3001` if port 3000 is in use. A different browser address has its own library.

The downloader verifies the SHA-256 hashes of [Qwen2.5 1.5B Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) and both [Argos Translate](https://github.com/argosopentech/argospm-index) English/Hindi packs. The model downloads total about 1.33 GB, in addition to Python packages. Qwen downloads can resume and interrupted language packs restart. After setup, local teaching runs on your computer without an internet connection or per-request fees.

**Moving from the standalone file?** Use **Settings → Save backup** in the file, then **Settings → Restore a backup** in the local classroom. Restoring replaces that classroom’s existing library.

<details>
<summary>Manual installation in your own virtual environment</summary>

Run these commands from the extracted project directory.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python get_model.py
python server.py
```

On Windows PowerShell, use `.\.venv\Scripts\Activate.ps1` to activate the virtual environment. On macOS and Linux you may need `python3` for the first command.

</details>

### Create your first AI lesson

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

With the server running on port 3000, use a second terminal in a Python virtual environment.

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
python tests/languages.py --ai
```

The tutor test and tests using `--ai` need Qwen. The multilingual AI test also needs the translation packs. Browser tests use fresh profiles and synthetic notes. Set `CHROMIUM_PATH` to use an existing Chromium installation. When testing with the server, `/Orbit.html` always loads the standalone edition and `/` enables the optional tutor if it is installed.

## Package the standalone app

The small download contains the same `Orbit.html` and `LICENSE` as the source tree. After editing either file, refresh the ZIP from the project directory with `python -m zipfile -c downloads/Orbit-Standalone.zip Orbit.html LICENSE`.
