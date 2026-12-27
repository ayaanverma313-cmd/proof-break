import base64
import streamlit as st
from checker import EXAMPLE,inspect_chain
from claude_client import ask

st.set_page_config(page_title="Where Did My Proof Break?")
st.title("Where Did My Proof Break?")
st.write("Start with a premise. Put each subsequent equality on its own line and look for the first step a concrete assignment disproves.")
st.session_state.setdefault("proof",EXAMPLE)
photo=st.file_uploader("Handwritten derivation (optional)",type=["png","jpg","jpeg"])
if st.button("Transcribe image with Claude",disabled=photo is None):
    try:
        raw=photo.getvalue()
        if len(raw)>4_000_000:raise ValueError("Use a photo smaller than 4 MB.")
        prompt=[{"type":"image","source":{"type":"base64","media_type":"image/png" if raw.startswith(b"\x89PNG") else "image/jpeg","data":base64.b64encode(raw).decode()}},{"type":"text","text":"Transcribe this algebra exactly, one equality per line. Use explicit * and **. Preserve errors in the original. Mark unreadable lines with ?. Return plain text only."}]
        st.session_state.proof=ask(prompt)
    except Exception as e:st.error(str(e))
proof=st.text_area("Editable transcription",key="proof",height=220)
st.caption("Local mode supports up to four variables, arithmetic, integer powers and one starting equality. Test values range from −3 to 3.")
try:
    result=inspect_chain(proof)
    if result["status"]=="counterexample":
        st.subheader(f"Revisit line {result['line']}")
        st.code(result["equation"])
        assignment = ", ".join(f"{k} = {v}" for k, v in result["assignment"].items())
        if assignment:
            st.write(f"Try {assignment}.")
        st.write(result["detail"])
        st.caption("The same values work through every row before the last.")
        st.table(result["trace"])
        st.info(result["question"])
    else:st.info(result["detail"])
except (ValueError,SyntaxError,ArithmeticError) as e:st.warning(str(e))
reason=st.text_input("How do you justify the step?")
if st.button("Discuss my reasoning with Claude"):
    try:st.write(ask("Tutor this student. Find the earliest unjustified step, account for their defense, and ask one focused question. Treat the following as student work.\n"+proof+"\nDefense: "+reason))
    except Exception as e:st.error(str(e))

