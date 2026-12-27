# Where Did My Proof Break?

Inspect an algebraic derivation one equality at a time. In the bundled false proof, cancelling a factor equal to zero appears to prove that two equals one.

## Follow the counterexample

Set `a = b = 1`. The app evaluates each side with the same assignment until the first failure. Here are the last two rows of the sample.

| Line | Equation | Left | Right |
| --- | --- | ---: | ---: |
| 4 | `(a-b)*(a+b) = b*(a-b)` | 0 | 0 |
| 5 | `a+b = b` | 2 | 1 |

Cancelling `a-b` divides by zero. The table keeps fractions exact and labels divisions by zero as `undefined`.

Run the checker tests with Python alone.

```sh
python -m unittest -v test_checker
```

## Run locally

Use Python 3.11 or newer. In a virtual environment in this repository, run:

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1
```

Claude features are optional. Set `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL` to an API key and a vision-capable Messages API model ID available to your account. Restart the app after setting them. Clicking a Claude control sends the selected material to Anthropic and may incur API charges. The local demo uses no key.

The local engine checks exact rational arithmetic over a finite grid and reports the earliest line contradicted by an assignment satisfying the previous lines. Edit any line to try a repair. No witness is inconclusive. For handwriting, upload a PNG or JPEG and ask Claude to transcribe it; correct the transcription before checking. You can also explain a disputed step and request a tutor response. Local checking is scoped to short algebraic equalities, while the optional tutor can discuss prose.

