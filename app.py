import streamlit as st
import rag_core as rag
import time
import audit
st.set_page_config(page_title="Company Assistant", page_icon="💬")
@st.cache_resource
def setup():
    rag.reset_index()      # drops the old sample docs
    rag.ingest_folder()
    return True

setup()  # runs once, not on every rerun
audit.init_db() # runs once, not on every rerun

st.title("Company Assistant")

# Sidebar: pretend login
user = st.sidebar.selectbox("Log in as", list(rag.ACCESS))
st.sidebar.write("Can access:", ", ".join(rag.ACCESS[user]))

st.sidebar.divider()
show_log = st.sidebar.checkbox("Show audit log")

if show_log:
    st.title("Audit log")
    filter_user = st.selectbox("Filter by user", ["(all)"] + list(rag.ACCESS))
    logs = audit.fetch_logs(None if filter_user == "(all)" else filter_user)
    if logs:
        st.dataframe(logs, use_container_width=True)
    else:
        st.info("No queries logged yet.")
    st.stop()   # don't render the chat below
size = st.sidebar.slider("Chunk size (words)", 30, 400, 120, 10)
overlap = st.sidebar.slider("Overlap (words)", 0, 100, 20, 5)
k = st.sidebar.slider("Chunks to retrieve (k)", 1, 6, 3)
if st.sidebar.button("Re-index docs folder"):
    rag.reset_index()
    n = rag.ingest_folder(size=size, overlap=overlap)
    st.sidebar.success(f"Indexed {n} chunks")

# Reset the chat when the user changes
if st.session_state.get("user") != user:
    st.session_state.user = user
    st.session_state.messages = []

# Show the history
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m.get("sources"):
            st.caption("Sources: " + ", ".join(m["sources"]))

# Handle a new question
if question := st.chat_input("Ask a question"):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    start = time.time()
    docs, metas, dists = rag.retrieve(question, user, k)
    sources = sorted({m["source"] for m in metas})

    with st.chat_message("assistant"):
        text = st.write_stream(rag.stream_answer(question, docs))
        st.caption("Sources: " + ", ".join(sources))
        with st.expander("Retrieved chunks (debug)"):
            for d, m, dist in zip(docs, metas, dists):
                st.markdown(f"**{m['source']}** ({m['dept']}), distance {dist:.3f}")
                st.text(d)

    audit.log_query(
        user, question, metas, dists, text,
        size, overlap, k,
        int((time.time() - start) * 1000),
    )

    st.session_state.messages.append(
        {"role": "assistant", "content": text, "sources": sources}
    )