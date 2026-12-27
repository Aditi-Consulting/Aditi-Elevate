import os
import time
import requests
import streamlit as st


# =========================================================
# CONFIGURATION
# =========================================================

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

APP_TITLE = "RAG Studio"

ALLOWED_FILE_TYPES = ["pdf", "txt", "docx", "md"]

INGESTION_POLL_INTERVAL = 1
INGESTION_TIMEOUT = 1800


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# CSS
# =========================================================

st.markdown(
    """
    <style>
        .block-container {
            max-width: 1250px;
            padding-top: 1.5rem;
            padding-bottom: 2rem;
        }

        .stButton button {
            border-radius: 8px;
        }

        div[data-testid="stMetric"] {
            border: 1px solid rgba(128,128,128,0.2);
            border-radius: 10px;
            padding: 15px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# SESSION STATE
# =========================================================

def initialise_state():

    defaults = {
        "api_client": requests.Session(),
        "authenticated": False,
        "user": None,
        "chat_history": [],
        "conversation_id": None,
        "conversations": [],
        "active_page": "Chat",
        "auth_checked": False,
    }

    for key, value in defaults.items():

        if key not in st.session_state:
            st.session_state[key] = value


initialise_state()

client = st.session_state.api_client


# =========================================================
# API HELPERS
# =========================================================

def api_request(method, endpoint, **kwargs):

    url = f"{API_BASE_URL}{endpoint}"

    timeout = kwargs.pop("timeout", 120)

    try:

        return client.request(
            method=method,
            url=url,
            timeout=timeout,
            **kwargs,
        )

    except requests.exceptions.ConnectionError:

        st.error(
            "Cannot connect to FastAPI. "
            "Make sure the backend is running."
        )

    except requests.exceptions.Timeout:

        st.error("Backend request timed out.")

    except requests.exceptions.RequestException as error:

        st.error(f"Request failed: {error}")

    return None


def get_api_error(response):

    if response is None:
        return "Backend connection failed."

    try:

        data = response.json()

        if isinstance(data, dict):
            return str(data.get("detail", data))

        return str(data)

    except ValueError:

        return response.text or "Unknown API error."


# =========================================================
# AUTHENTICATION
# =========================================================

def clear_authentication():

    st.session_state.authenticated = False
    st.session_state.user = None
    st.session_state.chat_history = []
    st.session_state.conversation_id = None
    st.session_state.conversations = []

    client.cookies.clear()


def check_session():

    if st.session_state.auth_checked:
        return

    st.session_state.auth_checked = True

    response = api_request("GET", "/session")

    if response is None:
        return

    if response.status_code == 200:

        data = response.json()

        st.session_state.authenticated = True
        st.session_state.user = data.get("user")

    else:

        clear_authentication()


def login_user(email, password):

    response = api_request(
        "POST",
        "/login",
        json={
            "email": email,
            "password": password,
        },
    )

    if response is None:
        return False

    if response.status_code == 200:

        data = response.json()

        st.session_state.authenticated = True
        st.session_state.user = data.get("user")
        st.session_state.chat_history = []
        st.session_state.conversation_id = None
        st.session_state.conversations = []

        return True

    st.error(get_api_error(response))

    return False


def register_user(username, email, password):

    response = api_request(
        "POST",
        "/register",
        json={
            "username": username,
            "email": email,
            "password": password,
        },
    )

    if response is None:
        return False

    if response.status_code in (200, 201):

        data = response.json()

        st.session_state.authenticated = True
        st.session_state.user = data.get("user")
        st.session_state.chat_history = []
        st.session_state.conversation_id = None
        st.session_state.conversations = []

        return True

    st.error(get_api_error(response))

    return False


def logout_user():

    response = api_request("POST", "/logout")

    if response is None:
        return

    if response.status_code not in (200, 204):

        st.error(get_api_error(response))
        return

    clear_authentication()

    st.session_state.auth_checked = True
    st.session_state.active_page = "Chat"

    st.rerun()


# =========================================================
# AUTHENTICATION UI
# =========================================================

def render_authentication():

    st.markdown(
        f"""
        <div style="text-align:center;">
            <h1>✦ {APP_TITLE}</h1>
            <p style="color:gray;">
                Your intelligent knowledge workspace
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _, centre, _ = st.columns([1, 2, 1])

    with centre:

        login_tab, register_tab = st.tabs(
            ["Login", "Create account"]
        )

        with login_tab:

            st.subheader("Welcome back")

            with st.form("login_form"):

                email = st.text_input("Email")

                password = st.text_input(
                    "Password",
                    type="password",
                )

                submitted = st.form_submit_button(
                    "Login",
                    use_container_width=True,
                )

                if submitted:

                    if not email or not password:

                        st.warning(
                            "Please enter your email and password."
                        )

                    elif login_user(email.strip(), password):

                        st.success("Login successful!")
                        st.rerun()

        with register_tab:

            st.subheader("Create your account")

            with st.form("register_form"):

                username = st.text_input("Full name")
                email = st.text_input("Email")

                password = st.text_input(
                    "Password",
                    type="password",
                )

                confirm_password = st.text_input(
                    "Confirm password",
                    type="password",
                )

                submitted = st.form_submit_button(
                    "Create account",
                    use_container_width=True,
                )

                if submitted:

                    if not all([
                        username.strip(),
                        email.strip(),
                        password,
                        confirm_password,
                    ]):

                        st.warning("Complete all fields.")

                    elif len(username.strip()) < 3:

                        st.warning(
                            "Name must contain at least 3 characters."
                        )

                    elif len(password) < 8:

                        st.warning(
                            "Password must contain at least 8 characters."
                        )

                    elif password != confirm_password:

                        st.error("Passwords do not match.")

                    elif register_user(
                        username.strip(),
                        email.strip(),
                        password,
                    ):

                        st.success("Account created!")
                        st.rerun()


# =========================================================
# PROFILE MENU
# =========================================================

def render_profile_menu():

    user = st.session_state.user or {}

    with st.popover("👤"):

        st.markdown("### My Profile")

        st.write(
            f"**{user.get('username', 'User')}**"
        )

        st.caption(user.get("email", ""))

        st.divider()

        if st.button(
            "Logout",
            use_container_width=True,
            key="profile_logout",
        ):

            logout_user()


# =========================================================
# DOCUMENT API
# =========================================================

def get_documents():

    response = api_request("GET", "/documents")

    if response is None:
        return []

    if response.status_code == 200:

        data = response.json()

        if isinstance(data, list):
            return data

        return data.get("documents", [])

    if response.status_code == 401:

        clear_authentication()
        st.rerun()

    st.error(get_api_error(response))

    return []


def extract_document_id(data):

    if not isinstance(data, dict):
        return None

    for key in (
        "document_id",
        "id",
        "documentId",
        "uuid",
    ):

        value = data.get(key)

        if value is not None and not isinstance(
            value,
            (dict, list),
        ):

            return str(value)

    for key in (
        "document",
        "data",
        "result",
        "uploaded_document",
    ):

        nested = data.get(key)

        if isinstance(nested, dict):

            document_id = extract_document_id(nested)

            if document_id:
                return document_id

    return None


def upload_document(uploaded_file):

    response = api_request(
        "POST",
        "/upload",
        files={
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                uploaded_file.type or "application/octet-stream",
            )
        },
        timeout=300,
    )

    if response is None:
        return None

    try:

        data = response.json()

    except ValueError:

        st.error("Backend returned a non-JSON response.")
        st.code(response.text)

        return None

    if response.status_code not in (200, 201, 202):

        st.error(get_api_error(response))

        return None

    document_id = extract_document_id(data)

    # Fallback: look for the uploaded file in the document list.
    if not document_id:

        documents = get_documents()

        for document in documents:

            filename = (
                document.get("filename")
                or document.get("file_name")
                or document.get("original_filename")
            )

            if filename == uploaded_file.name:

                document_id = (
                    document.get("document_id")
                    or document.get("id")
                )

                if document_id:
                    break

    if not document_id:

        st.error(
            "Upload succeeded, but the document ID "
            "could not be identified."
        )

        st.json(data)

        return None

    data["document_id"] = str(document_id)

    return data
# =========================================================
# DOCUMENT STATUS
# =========================================================

def get_document_status(document_id):

    response = api_request(
        "GET",
        f"/documents/{document_id}/status",
        timeout=20,
    )

    if response is None:
        return None

    if response.status_code == 401:

        clear_authentication()
        st.rerun()

    if response.status_code != 200:

        st.error(get_api_error(response))

        return None

    return response.json()


def delete_document(document_id):

    response = api_request(
        "DELETE",
        f"/documents/{document_id}",
    )

    if response is None:
        return False

    if response.status_code in (200, 204):
        return True

    st.error(get_api_error(response))

    return False


# =========================================================
# INGESTION STAGE NORMALISATION
# =========================================================

INGESTION_STAGES = [
    ("upload", "Document uploaded"),
    ("extraction", "Extracting document text"),
    ("chunking", "Splitting text into chunks"),
    ("embedding", "Generating embeddings"),
    ("indexing", "Storing vectors in FAISS"),
    ("completed", "Document indexing completed"),
]


STAGE_ALIASES = {
    "uploaded": "upload",
    "uploading": "upload",

    "extract": "extraction",
    "extracting": "extraction",
    "extracted": "extraction",
    "text_extraction": "extraction",
    "extracting_text": "extraction",

    "chunk": "chunking",
    "chunked": "chunking",
    "splitting": "chunking",
    "splitting_text": "chunking",

    "embed": "embedding",
    "embeddings": "embedding",
    "generating_embeddings": "embedding",
    "generating_embedding": "embedding",

    "faiss": "indexing",
    "index": "indexing",
    "indexing": "indexing",
    "saving_index": "indexing",

    "indexed": "completed",
    "complete": "completed",
    "completed": "completed",
    "success": "completed",
    "finished": "completed",
}


def normalise_stage(stage):

    stage = str(stage or "upload").lower().strip()

    return STAGE_ALIASES.get(stage, stage)


# =========================================================
# LIVE INGESTION CHECKLIST
# =========================================================

def render_ingestion_checklist(
    document_id,
    uploaded_filename,
):

    stage_container = st.container(border=True)

    start_time = time.time()

    while True:

        elapsed = time.time() - start_time

        if elapsed > INGESTION_TIMEOUT:

            with stage_container:

                st.error(
                    "Document ingestion timed out. "
                    "Check the FastAPI logs."
                )

            return False

        data = get_document_status(document_id)

        if data is None:

            with stage_container:

                st.warning(
                    "Could not retrieve the ingestion status."
                )

            time.sleep(INGESTION_POLL_INTERVAL)
            continue

        status = str(
            data.get(
                "status",
                data.get("ingestion_status", "processing"),
            )
        ).lower().strip()

        current_stage = normalise_stage(
            data.get(
                "stage",
                data.get("ingestion_stage", "upload"),
            )
        )

        error = (
            data.get("error")
            or data.get("error_message")
        )

        completed = status in (
            "indexed",
            "completed",
            "success",
            "finished",
        )

        failed = status in (
            "failed",
            "error",
        )

        stage_keys = [
            stage[0]
            for stage in INGESTION_STAGES
        ]

        if completed:

            current_index = len(INGESTION_STAGES) - 1

        elif current_stage in stage_keys:

            current_index = stage_keys.index(current_stage)

        else:

            current_index = 0

        with stage_container:

            st.markdown("### Document ingestion")

            st.caption(uploaded_filename)

            if completed:

                progress = 100

            else:

                progress = (
                    current_index / len(INGESTION_STAGES)
                ) * 100

            st.progress(int(progress))

            for index, (stage_key, stage_label) in enumerate(
                INGESTION_STAGES
            ):

                if completed:

                    icon = "☑️"

                elif failed and index == current_index:

                    icon = "❌"

                elif index < current_index:

                    icon = "☑️"

                elif index == current_index:

                    icon = "🔄"

                else:

                    icon = "⬜"

                st.markdown(
                    f"{icon} **{stage_label}**"
                )

            if completed:

                st.success(
                    "Document successfully indexed!"
                )

                return True

            if failed:

                st.error(
                    f"Ingestion failed: {error or 'Unknown error'}"
                )

                return False

            st.caption(
                f"Current backend stage: {current_stage}"
            )

        time.sleep(INGESTION_POLL_INTERVAL)


# =========================================================
# DOCUMENT UPLOAD PAGE
# =========================================================

def render_document_upload():

    st.subheader("Upload documents")

    st.write(
        "Upload documents to build your knowledge base."
    )

    uploaded_files = st.file_uploader(
        "Choose documents",
        type=ALLOWED_FILE_TYPES,
        accept_multiple_files=True,
        key="document_uploader",
    )

    if uploaded_files:

        st.write(
            f"Selected files: {len(uploaded_files)}"
        )

        for file in uploaded_files:

            st.write(f"📄 {file.name}")

        if st.button(
            "Upload and process",
            type="primary",
            use_container_width=True,
        ):

            for uploaded_file in uploaded_files:

                st.divider()

                st.write(
                    f"Processing: **{uploaded_file.name}**"
                )

                result = upload_document(uploaded_file)

                if not result:
                    continue

                document_id = result["document_id"]

                render_ingestion_checklist(
                    document_id,
                    uploaded_file.name,
                )

            st.rerun()


# =========================================================
# DOCUMENT LIBRARY
# =========================================================

def render_document_library():

    st.subheader("Your document library")

    documents = get_documents()

    if not documents:

        st.info(
            "No documents found. Upload a document to get started."
        )

        return

    st.write(
        f"Total documents: **{len(documents)}**"
    )

    for document in documents:

        document_id = (
            document.get("id")
            or document.get("document_id")
        )

        filename = document.get(
            "filename",
            document.get("file_name", "Untitled document"),
        )

        status = document.get(
            "status",
            document.get("ingestion_status", "unknown"),
        )

        with st.container(border=True):

            col1, col2 = st.columns([5, 1])

            with col1:

                st.markdown(f"**📄 {filename}**")

                st.caption(
                    f"Document ID: {document_id}"
                )

                st.caption(
                    f"Status: {str(status).title()}"
                )

            with col2:

                if st.button(
                    "Delete",
                    key=f"delete_document_{document_id}",
                ):

                    if delete_document(document_id):

                        st.success("Document deleted.")
                        st.rerun()


def render_documents_page():

    st.title("Document management")

    upload_tab, library_tab = st.tabs(
        ["Upload documents", "Document library"]
    )

    with upload_tab:

        render_document_upload()

    with library_tab:

        render_document_library()


# =========================================================
# CONVERSATION API
# =========================================================

def get_conversations():

    response = api_request(
        "GET",
        "/conversations",
    )

    if response is None:
        return []

    if response.status_code == 200:

        data = response.json()

        if isinstance(data, list):
            return data

        return data.get("conversations", [])

    if response.status_code == 401:

        clear_authentication()
        st.rerun()

    st.error(get_api_error(response))

    return []


def create_new_conversation_api():

    response = api_request(
        "POST",
        "/conversations",
        json={},
    )

    if response is None:
        return None

    if response.status_code in (200, 201):

        data = response.json()

        return (
            data.get("conversation_id")
            or data.get("id")
        )

    st.error(get_api_error(response))

    return None


def get_conversation(conversation_id):

    response = api_request(
        "GET",
        f"/conversations/{conversation_id}",
    )

    if response is None:
        return None

    if response.status_code == 200:
        return response.json()

    if response.status_code == 401:

        clear_authentication()
        st.rerun()

    st.error(get_api_error(response))

    return None


def delete_conversation_api(conversation_id):

    response = api_request(
        "DELETE",
        f"/conversations/{conversation_id}",
    )

    if response is None:
        return False

    if response.status_code in (200, 204):
        return True

    st.error(get_api_error(response))

    return False


# =========================================================
# CONVERSATION MANAGEMENT
# =========================================================

def start_new_conversation():

    st.session_state.conversation_id = None
    st.session_state.chat_history = []

    st.rerun()


def select_conversation(conversation_id):

    data = get_conversation(conversation_id)

    if data is None:
        return

    st.session_state.conversation_id = conversation_id

    st.session_state.chat_history = data.get(
        "messages",
        [],
    )

    st.session_state.active_page = "Chat"

    st.rerun()
# =========================================================
# SIDEBAR
# =========================================================

def render_conversation_sidebar():

    with st.sidebar:

        st.title("✦ RAG Studio")

        if st.button(
            "+ New chat",
            use_container_width=True,
            type="primary",
            key="new_conversation_button",
        ):

            start_new_conversation()

        st.divider()

        st.markdown("### Conversations")

        conversations = get_conversations()

        st.session_state.conversations = conversations

        if not conversations:

            st.caption(
                "Your conversations will appear here."
            )

        for conversation in conversations:

            conversation_id = (
                conversation.get("id")
                or conversation.get("conversation_id")
            )

            title = conversation.get(
                "title",
                "New conversation",
            )

            if not conversation_id:
                continue

            col1, col2 = st.columns([5, 1])

            with col1:

                if st.button(
                    title,
                    key=f"conversation_{conversation_id}",
                    use_container_width=True,
                ):

                    select_conversation(conversation_id)

            with col2:

                with st.popover(
                    "⋮",
                    key=f"conversation_menu_{conversation_id}",
                ):

                    if st.button(
                        "Delete conversation",
                        key=f"delete_conversation_{conversation_id}",
                    ):

                        if delete_conversation_api(
                            conversation_id
                        ):

                            if (
                                st.session_state.conversation_id
                                == conversation_id
                            ):

                                st.session_state.conversation_id = None
                                st.session_state.chat_history = []

                            st.rerun()

        st.divider()

        st.markdown("### Navigation")

        st.radio(
            "Pages",
            ["Chat", "Documents"],
            key="active_page",
            label_visibility="collapsed",
        )


# =========================================================
# CHAT API
# =========================================================

def send_chat_message(query):

    conversation_id = st.session_state.conversation_id

    if not conversation_id:

        conversation_id = create_new_conversation_api()

        if not conversation_id:
            return None

        st.session_state.conversation_id = conversation_id

    response = api_request(
        "POST",
        "/chat",
        json={
            "conversation_id": conversation_id,
            "query": query,
            "top_k": 5,
        },
        timeout=300,
    )

    if response is None:
        return None

    if response.status_code == 200:
        return response.json()

    if response.status_code == 401:

        clear_authentication()
        st.rerun()

    st.error(get_api_error(response))

    return None


# =========================================================
# RAGAS EVALUATION RENDERING
# =========================================================

def render_evaluation(evaluation):

    if not isinstance(evaluation, dict) or not evaluation:
        return

    status = evaluation.get("status", "unknown")

    with st.expander("📊 RAG Evaluation", expanded=False):

        if status == "completed":

            st.success("Evaluation completed")

            faithfulness = evaluation.get("faithfulness")
            relevancy = evaluation.get("answer_relevancy")

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    label="Faithfulness",
                    value=(
                        f"{float(faithfulness) * 100:.1f}%"
                        if faithfulness is not None
                        else "N/A"
                    ),
                )
                if faithfulness is not None:
                    st.progress(max(0.0, min(1.0, float(faithfulness))))

            with col2:
                st.metric(
                    label="Answer relevancy",
                    value=(
                        f"{float(relevancy) * 100:.1f}%"
                        if relevancy is not None
                        else "N/A"
                    ),
                )
                if relevancy is not None:
                    st.progress(max(0.0, min(1.0, float(relevancy))))

            st.caption(
                f"Evaluator: {evaluation.get('model', 'Unknown')}"
            )

        elif status == "failed":
            st.error("Evaluation failed.")
            if evaluation.get("reason"):
                st.caption(str(evaluation["reason"]))

        elif status == "skipped":
            st.warning(
                evaluation.get("reason", "Evaluation was skipped.")
            )

        else:
            st.info(f"Evaluation status: {status}")


# =========================================================
# CHAT MESSAGE RENDERING WITH CITATIONS
# =========================================================

def render_chat_message(message):

    role = message.get("role", "assistant")
    content = message.get("content", "")

    if role not in ("user", "assistant"):
        return

    with st.chat_message(role):

        st.markdown(content)

        if role == "assistant":
            render_evaluation(message.get("evaluation", {}))

        sources = message.get("sources", [])

        if role == "assistant" and sources:

            with st.expander(f"📚 Sources ({len(sources)})"):

                for index, source in enumerate(sources, start=1):

                    if not isinstance(source, dict):
                        st.write(f"[{index}] {source}")
                        continue

                    source_number = source.get("source", index)
                    filename = source.get("filename", "Unknown document")
                    page = source.get("page")
                    chunk_index = source.get("chunk_index")

                    st.markdown(f"### [{source_number}] {filename}")

                    if page is not None:
                        st.caption(f"Page: {page}")

                    if chunk_index is not None:
                        st.caption(f"Chunk: {chunk_index}")

                    supporting_text = source.get("content")
                    if supporting_text:
                        st.write(supporting_text)

                    st.divider()


# =========================================================
# CHAT INTERFACE WITH ATTACHMENTS
# =========================================================

def render_chat():

    st.title("RAG Assistant")

    st.caption(
        "Ask questions about your documents or upload new documents."
    )

    # Render previous conversation messages.
    for message in st.session_state.chat_history:

        render_chat_message(message)

    chat_input = st.chat_input(
        "Ask something about your documents...",
        accept_file="multiple",
        file_type=ALLOWED_FILE_TYPES,
        key="rag_chat_input",
    )

    if chat_input is None:
        return

    query = (chat_input.text or "").strip()

    uploaded_files = chat_input.files or []

    upload_success = True

    # -----------------------------------------------------
    # UPLOAD ATTACHMENTS
    # -----------------------------------------------------

    if uploaded_files:

        with st.chat_message("assistant"):

            st.markdown("### Document ingestion")

            for uploaded_file in uploaded_files:

                st.write(
                    f"📄 {uploaded_file.name}"
                )

                result = upload_document(uploaded_file)

                if not result:

                    upload_success = False
                    continue

                document_id = result["document_id"]

                completed = render_ingestion_checklist(
                    document_id,
                    uploaded_file.name,
                )

                if not completed:
                    upload_success = False

        if upload_success:

            st.toast(
                "Documents uploaded and indexed!",
                icon="✅",
            )

        else:

            st.warning(
                "One or more documents could not be processed."
            )

    # -----------------------------------------------------
    # UPLOAD WITHOUT QUESTION
    # -----------------------------------------------------

    if not query:
        return

    # -----------------------------------------------------
    # USER MESSAGE
    # -----------------------------------------------------

    st.session_state.chat_history.append(
        {
            "role": "user",
            "content": query,
        }
    )

    with st.chat_message("user"):

        st.markdown(query)

        if uploaded_files:

            st.caption(
                "📎 " + ", ".join(
                    file.name for file in uploaded_files
                )
            )

    # -----------------------------------------------------
    # RAG RESPONSE
    # -----------------------------------------------------

    result = None

    if not upload_success:

        st.warning(
            "Some documents failed to process. "
            "The question will still be sent to the RAG agent."
        )

    with st.chat_message("assistant"):

        with st.status(
            "Analyzing your documents...",
            expanded=False,
        ) as analysis_status:

            result = send_chat_message(query)

            if result:
                analysis_status.update(
                    label="Analysis complete",
                    state="complete",
                    expanded=False,
                )
            else:
                analysis_status.update(
                    label="Unable to generate response",
                    state="error",
                    expanded=True,
                )

        if result:

            answer = result.get(
                "answer",
                "I couldn't generate an answer.",
            )

            sources = result.get("sources", [])
            evaluation = result.get("evaluation", {})

            st.markdown(answer)

            # Keep evaluation and citations attached to this response.
            st.session_state.chat_history.append(
                {
                    "role": "assistant",
                    "content": answer,
                    "sources": sources,
                    "evaluation": evaluation,
                }
            )

            render_evaluation(evaluation)

            if sources:

                with st.expander(f"📚 Sources ({len(sources)})"):

                    for index, source in enumerate(sources, start=1):

                        if not isinstance(source, dict):
                            st.write(f"[{index}] {source}")
                            continue

                        source_number = source.get("source", index)
                        filename = source.get("filename", "Unknown document")
                        page = source.get("page")
                        chunk_index = source.get("chunk_index")

                        st.markdown(f"### [{source_number}] {filename}")

                        if page is not None:
                            st.caption(f"Page: {page}")

                        if chunk_index is not None:
                            st.caption(f"Chunk: {chunk_index}")

                        supporting_text = source.get("content")
                        if supporting_text:
                            st.write(supporting_text)

                        st.divider()

            # Refresh sidebar to display the conversation title.
            st.rerun()

        else:
            st.error(
                "Unable to generate a response. "
                "Please try again."
            )


# =========================================================
# MAIN APPLICATION
# =========================================================

def render_application():

    render_conversation_sidebar()

    user = st.session_state.user or {}

    col1, col2 = st.columns([8, 1])

    with col1:

        st.markdown(
            f"Welcome, **{user.get('username', 'User')}**"
        )

    with col2:

        render_profile_menu()

    st.divider()

    if st.session_state.active_page == "Chat":

        render_chat()

    elif st.session_state.active_page == "Documents":

        render_documents_page()


# =========================================================
# ENTRY POINT
# =========================================================

def main():

    check_session()

    if not st.session_state.authenticated:

        render_authentication()

    else:

        render_application()


if __name__ == "__main__":

    main()