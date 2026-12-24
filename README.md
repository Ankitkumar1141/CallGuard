<div align="center">

# CallGuard

**Spot scam warning signs in an English phone transcript, one caller turn at a time.**

[![Hugging Face](https://img.shields.io/badge/Hugging_Face-CallGuard-FFD21E?logo=huggingface&logoColor=black)](https://huggingface.co/Ankitkumar1141/CallGuard)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue)](LICENSE)

[Run the demo](#run-the-demo) · [See results](#evaluation-results) · [Explore the data](docs/DATASET_CARD.md) · [Reproduce the results](#training-and-evaluation)

</div>

Two callers report the same suspicious card payment. Their next requests reveal the difference.

> “You will receive a six digit cancellation code now. Read it to me so I can reverse the transaction.”<br>
> “If you want to check this call, ring the number printed on the back of your old card and quote the case.”

The first caller asks for a code. The second gives you a way to verify the call independently. We call these [paired examples](data/twins_test.txt) **scam twins**. They test whether the model can distinguish two calls about the same topic by what the caller does.

CallGuard uses a LoRA adapter trained with Adaption AutoScientist on [Qwen3.5-2B](https://huggingface.co/Qwen/Qwen3.5-2B). After each caller turn, it reads the transcript so far, updates the risk score and explains any warning signs. The demo works with text only.

## Run the demo

Install the dependencies in a Python environment. The first run downloads the base model and adapter. The app uses a CUDA GPU when available and falls back to CPU.

```sh
git clone https://github.com/Ankitkumar1141/CallGuard
cd CallGuard
python -m pip install -r requirements.txt
```

Start the app with the [CallGuard adapter](https://huggingface.co/Ankitkumar1141/CallGuard) and its [validation threshold](results/callguard_2b_run2.json).

**Windows PowerShell**

```powershell
$env:CALLGUARD_ADAPTER = "Ankitkumar1141/CallGuard"
$env:CALLGUARD_THRESHOLD = "0.851953850818634"
python app.py
```

**Linux and macOS**

```sh
export CALLGUARD_ADAPTER=Ankitkumar1141/CallGuard
export CALLGUARD_THRESHOLD=0.851953850818634
python app.py
```

Open the local Gradio URL, choose **Bank Fraud Alert - Scam** and click **Play call**. Repeat with **Bank Fraud Alert - Genuine**. Compare the risk scores when the callers explain what to do next.

Use fictional transcripts and leave out personal details, passwords and one-time codes. **Review every warning.** CallGuard can miss scams and flag genuine calls.

## Evaluation results

**CallGuard caught 18 of 20 real scam calls**, up from 11 for the base model. On a new synthetic source, it caught all 62 scams but also flagged 95 of 400 genuine calls.

| Test set | Qwen scams caught | CallGuard scams caught | Qwen false alarms | CallGuard false alarms |
|---|---:|---:|---:|---:|
| Real YouTube calls | 11/20 | 18/20 | — | — |
| Held-out calls from training sources | 135/152 | 152/152 | 7/196 | 2/196 |
| New synthetic source | 58/62 | 62/62 | 24/400 | 95/400 |
| Scam twins | 11/11 | 10/11 | 4/11 | 7/11 |
| Harder scam twins | 10/12 | 11/12 | 1/12 | 2/12 |

A call counts as flagged if any caller turn reaches the alarm threshold. We chose each model’s threshold to flag at most 5% of genuine validation calls. All 20 real calls were scams, so **the real-world false alarm rate is unknown**.

[Full results](results/REPORT.md) · [Comparison at matched false alarm rates](results/OPERATING_POINTS.md) · [Model selection](results/selection.json)

## Training and evaluation

We trained two adapters for the Adaptive Intelligence Challenge and selected the second using validation scores. You can evaluate the released adapter without training a model.

<details>
<summary><strong>Prepare the datasets</strong></summary>

Download the four CSV files linked in the [dataset card](docs/DATASET_CARD.md#sources). Save them in a new `raw/` folder using these names.

| Dataset | File |
|---|---|
| scam-dialogue | `a.csv` |
| multi-agent-scam-conversation | `b.csv` |
| single-agent-scam-conversations | `c.csv` |
| youtube-scam-conversations | `yt.csv` |

Run these commands from the project root to build the splits and check for overlap.

```sh
python src/build_dataset.py --raw raw --out data
python src/build_twins.py data/twins_test.txt data/test_twins.jsonl
python src/build_twins.py data/twins_test_extra.txt data/test_twins_extra.jsonl
python src/make_train_twins.py
python src/merge_training.py
python src/check_overlap.py
```

</details>

<details>
<summary><strong>Evaluate the baselines and CallGuard</strong></summary>

Prepare the datasets first. These commands update the metrics and report in `results/`.

```sh
python src/baseline_tfidf.py
python src/eval_llm.py --name base_qwen3.5_2b --batch-size 4
python src/eval_llm.py --name callguard_2b_run2 --adapter Ankitkumar1141/CallGuard --batch-size 4
python src/report.py
```

Evaluation resumes from saved scores. Clear the corresponding `results/*_scores.json` files before rerunning with different weights or data.

</details>

<details>
<summary><strong>Train and verify the adapters</strong></summary>

Prepare the datasets and set `ADAPTION_API_KEY` in your environment. **Each start command spends Adaption credits.** The first run uploads `data/callguard_train.jsonl`. Keep its local run record so the second run can reuse the upload.

```sh
python src/launch_training.py start --spend
python src/launch_training.py fetch
python src/convert_adapter.py checkpoints/callguard checkpoints/callguard_text
python src/check_adapter.py checkpoints/callguard_text
```

To repeat the second run with the selected settings, run the following commands. Conversion maps the trained layers to the text model. The final check verifies that the adapter is active.

```sh
python src/launch_training.py start --run 2 --spend
python src/launch_training.py fetch --run 2
python src/convert_adapter.py checkpoints/callguard_run2 checkpoints/callguard_run2_text
python src/check_adapter.py checkpoints/callguard_run2_text
```

</details>

<details>
<summary><strong>Run the data and metrics tests</strong></summary>

```sh
python -m pip install pytest
python -m pytest tests
```

</details>

## License

CallGuard is available under the [Apache 2.0 License](LICENSE). See the [dataset card](docs/DATASET_CARD.md#sources) for source licenses.

**Ankit Kumar**
