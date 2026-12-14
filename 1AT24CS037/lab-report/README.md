# Syllabus-aligned AI lab report experiments

The existing numbered program folders remain unchanged. These eight folders contain the corresponding syllabus-aligned implementations used for the revised laboratory report.

Python 3.10+, Tkinter, PySide6 (for experiment 3). Experiment 2 adds AC-3 to the original N-Queens visualizer. The grid-based experiment 1 and frame model in experiment 4 are new adaptations of the earlier search and promotion examples.

Run experiments 1–6 with `python 1/main.py` (replace 1 with the experiment number). For 7 and 8, run `python 7/exp7.py` or `python 8/exp8.py`. The local Qwen2.5-0.5B-Instruct Q4_K_M model was served using llama.cpp:
```sh
llama-server -m Qwen2.5-0.5B-Instruct-Q4_K_M.gguf --host 127.0.0.1 --port 18282 -t 4 -c 2048 --alias qwen2.5-0.5b
```
Experiment 5 uses the same endpoint. `python show_llm.py 7` or `python show_llm.py 8` displays actual inference results in Tkinter (capture requires xdotool and ImageMagick). The `capture.py` harness runs the graphical result cases. For Qt headless rendering, set `QT_QPA_PLATFORM=offscreen`.
Model output is not guaranteed; the recorded small-sample evaluation includes actual errors.
