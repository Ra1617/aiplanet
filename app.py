"""Main Streamlit application for AI Math Mentor."""
import streamlit as st
import tempfile
import os
from pathlib import Path
from typing import Dict, Any, Optional
import json

# Configure page
st.set_page_config(
    page_title="AI Math Mentor",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'extracted_text' not in st.session_state:
    st.session_state.extracted_text = ""
if 'ocr_confidence' not in st.session_state:
    st.session_state.ocr_confidence = None
if 'asr_confidence' not in st.session_state:
    st.session_state.asr_confidence = None
if 'agent_trace' not in st.session_state:
    st.session_state.agent_trace = []
if 'solution' not in st.session_state:
    st.session_state.solution = None
if 'rag_context' not in st.session_state:
    st.session_state.rag_context = []

# Import modules (with error handling)
try:
    from utils.config import Config
    Config.validate()
except Exception as e:
    st.error(f"Configuration error: {e}")
    st.stop()

try:
    from multimodal.ocr import OCRHandler
    from rag.retrieval import RAGRetriever
    from agents.parser import ParserAgent
    from agents.router import IntentRouterAgent
    from agents.solver import SolverAgent
    from agents.verifier import VerifierAgent
    from agents.explainer import ExplainerAgent
    from memory.store import MemoryStore
    from hitl.triggers import check_hitl_triggers, HITLTrigger
except ImportError as e:
    st.error(f"Import error: {e}. Please install all dependencies.")
    st.stop()

# Import ASR with graceful error handling (may have conflicts)
ASRHandler = None
try:
    from multimodal.asr import ASRHandler
except (ImportError, TypeError, AttributeError, ValueError) as e:
    st.warning(f"ASR (Audio) feature unavailable: {e}. Audio input will be disabled.")
    ASRHandler = None

# Initialize components (cache to avoid re-initialization)
@st.cache_resource
def init_components():
    """Initialize all system components."""
    try:
        ocr_handler = OCRHandler()
        asr_handler = None
        if ASRHandler is not None:
            try:
                asr_handler = ASRHandler()
            except Exception as e:
                st.warning(f"Could not initialize ASR handler: {e}")
        
        rag_retriever = RAGRetriever()
        memory_store = MemoryStore()
        
        return {
            'ocr': ocr_handler,
            'asr': asr_handler,
            'rag': rag_retriever,
            'memory': memory_store
        }
    except Exception as e:
        st.error(f"Initialization error: {e}")
        return None

components = init_components()
if components is None:
    st.stop()

# Initialize agents
parser_agent = ParserAgent()
router_agent = IntentRouterAgent()
solver_agent = SolverAgent()
verifier_agent = VerifierAgent()
explainer_agent = ExplainerAgent()


def add_to_trace(agent_name: str, status: str, data: Dict[str, Any], confidence: float = 0.0):
    """Add entry to agent trace."""
    st.session_state.agent_trace.append({
        "agent": agent_name,
        "status": status,
        "data": data,
        "confidence": confidence
    })


def process_problem(problem_text: str):
    """Process a math problem through the full pipeline."""
    try:
        # Clear previous trace
        st.session_state.agent_trace = []
        
        # 1. Parser Agent
        with st.spinner("Parsing problem..."):
            parser_result = parser_agent.process({"text": problem_text})
            add_to_trace("Parser", parser_result.status.value, parser_result.data, parser_result.confidence)
            
            if parser_result.status.value == "needs_input":
                st.warning("⚠️ Problem needs clarification")
                return None
            
            parsed_data = parser_result.data
        
        # 2. Intent Router Agent
        with st.spinner("Classifying problem..."):
            router_result = router_agent.process({"problem_text": parsed_data.get("problem_text", problem_text)})
            add_to_trace("Router", router_result.status.value, router_result.data, router_result.confidence)
            
            problem_type = router_result.data.get("problem_type", "unknown")
            solver_strategy = router_result.data.get("solver_strategy", "general")
        
        # 3. RAG Retrieval
        with st.spinner("Retrieving relevant knowledge..."):
            rag_results = components['rag'].retrieve(parsed_data.get("problem_text", problem_text))
            st.session_state.rag_context = rag_results
            
            if not rag_results:
                st.warning("⚠️ No relevant knowledge found in knowledge base")
            else:
                add_to_trace("RAG", "success", {"retrieved_count": len(rag_results)})
        
        # 4. Check memory for similar problems
        similar_problems = components['memory'].find_similar_problems(
            parsed_data.get("problem_text", problem_text)
        )
        
        if similar_problems:
            add_to_trace("Memory", "success", {"similar_count": len(similar_problems)})
        
        # 5. Solver Agent
        with st.spinner("Solving problem..."):
            solver_input = {
                "problem_text": parsed_data.get("problem_text", problem_text),
                "rag_context": rag_results,
                "problem_type": problem_type,
                "solver_strategy": solver_strategy,
                "similar_problems": similar_problems
            }
            
            solver_result = solver_agent.process(solver_input)
            add_to_trace("Solver", solver_result.status.value, solver_result.data, solver_result.confidence)
            
            if not solver_result.data.get("sufficient_context", True):
                st.warning("⚠️ Solver reports insufficient context")
        
        # 6. Verifier Agent
        with st.spinner("Verifying solution..."):
            verifier_input = {
                "problem_text": parsed_data.get("problem_text", problem_text),
                "solution": solver_result.data
            }
            
            verifier_result = verifier_agent.process(verifier_input)
            add_to_trace("Verifier", verifier_result.status.value, verifier_result.data, verifier_result.confidence)
        
        # 7. Explainer Agent
        with st.spinner("Generating explanation..."):
            explainer_input = {
                "problem_text": parsed_data.get("problem_text", problem_text),
                "solution": solver_result.data
            }
            
            explainer_result = explainer_agent.process(explainer_input)
            add_to_trace("Explainer", explainer_result.status.value, explainer_result.data)
        
        # Store in memory
        problem_id = components['memory'].store_problem(
            original_input=problem_text,
            parsed_problem=parsed_data,
            problem_text=parsed_data.get("problem_text", problem_text),
            problem_type=problem_type
        )
        
        solution_id = components['memory'].store_solution(
            problem_id=problem_id,
            answer=solver_result.data.get("answer", ""),
            solution_steps=solver_result.data.get("solution_steps", []),
            method=solver_result.data.get("method", ""),
            confidence=solver_result.confidence
        )
        
        components['memory'].store_rag_context(problem_id, rag_results)
        
        if verifier_result.status.value == "success":
            components['memory'].store_verification(
                solution_id=solution_id,
                is_correct=verifier_result.data.get("is_correct", False),
                confidence=verifier_result.confidence,
                issues=verifier_result.data.get("issues", [])
            )
        
        # Return complete result
        return {
            "problem_text": parsed_data.get("problem_text", problem_text),
            "problem_type": problem_type,
            "solution": solver_result.data,
            "verification": verifier_result.data,
            "explanation": explainer_result.data,
            "solution_id": solution_id
        }
    
    except Exception as e:
        st.error(f"Error processing problem: {e}")
        import traceback
        st.code(traceback.format_exc())
        return None


# UI Layout
st.title("📚 AI Math Mentor")
st.markdown("A multimodal AI tutor for JEE-level mathematics")

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    input_mode = st.radio(
        "Input Mode",
        ["Text", "Image (OCR)", "Audio (ASR)"],
        index=0
    )
    
    st.divider()
    st.header("📊 Confidence Thresholds")
    st.slider("OCR Confidence", 0.0, 1.0, Config.OCR_CONFIDENCE_THRESHOLD, 0.1, disabled=True)
    st.slider("ASR Confidence", 0.0, 1.0, Config.ASR_CONFIDENCE_THRESHOLD, 0.1, disabled=True)
    st.slider("Verifier Confidence", 0.0, 1.0, Config.VERIFIER_CONFIDENCE_THRESHOLD, 0.1, disabled=True)

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.header("Input")
    
    problem_text = ""
    extraction_confidence = None
    
    if input_mode == "Text":
        problem_text = st.text_area(
            "Enter math problem",
            value=st.session_state.extracted_text,
            height=150,
            placeholder="e.g., Solve for x: 2x² + 5x - 3 = 0"
        )
        st.session_state.extracted_text = problem_text
    
    elif input_mode == "Image (OCR)":
        uploaded_image = st.file_uploader("Upload image", type=["png", "jpg", "jpeg"])
        
        if uploaded_image:
            # Display image
            st.image(uploaded_image, caption="Uploaded Image", use_container_width=True)
            
            if st.button("Extract Text from Image"):
                with st.spinner("Extracting text with OCR..."):
                    # Save to temp file
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp:
                        tmp.write(uploaded_image.read())
                        tmp_path = tmp.name
                    
                    try:
                        extracted, confidence = components['ocr'].extract_text(tmp_path)
                        st.session_state.extracted_text = extracted
                        st.session_state.ocr_confidence = confidence
                        
                        problem_text = extracted
                        extraction_confidence = confidence
                        
                        st.success(f"Text extracted (confidence: {confidence:.2%})")
                        
                        # Check HITL trigger
                        triggers = check_hitl_triggers(ocr_confidence=confidence)
                        if triggers:
                            st.warning(f"⚠️ HITL triggered: {[t.value for t in triggers]}")
                    
                    finally:
                        if os.path.exists(tmp_path):
                            os.unlink(tmp_path)
        
        problem_text = st.text_area(
            "Edit extracted text",
            value=st.session_state.extracted_text,
            height=150
        )
        st.session_state.extracted_text = problem_text
    
    elif input_mode == "Audio (ASR)":
        if components['asr'] is None:
            st.error("⚠️ Audio (ASR) feature is not available. Please use Text or Image input mode.")
            st.info("ASR requires the OpenAI Whisper package, which has installation conflicts on this system.")
            problem_text = st.text_area(
                "You can still type your problem here:",
                value=st.session_state.extracted_text,
                height=150
            )
            st.session_state.extracted_text = problem_text
        else:
            uploaded_audio = st.file_uploader("Upload audio", type=["wav", "mp3", "m4a"])
            
            if uploaded_audio:
                st.audio(uploaded_audio)
                
                if st.button("Transcribe Audio"):
                    with st.spinner("Transcribing with Whisper..."):
                        # Save to temp file
                        file_ext = Path(uploaded_audio.name).suffix
                        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp:
                            tmp.write(uploaded_audio.read())
                            tmp_path = tmp.name
                        
                        try:
                            transcribed, confidence = components['asr'].extract_text(tmp_path)
                            st.session_state.extracted_text = transcribed
                            st.session_state.asr_confidence = confidence
                            
                            problem_text = transcribed
                            extraction_confidence = confidence
                            
                            st.success(f"Audio transcribed (confidence: {confidence:.2%})")
                            
                            # Check HITL trigger
                            triggers = check_hitl_triggers(asr_confidence=confidence)
                            if triggers:
                                st.warning(f"⚠️ HITL triggered: {[t.value for t in triggers]}")
                        
                        finally:
                            if os.path.exists(tmp_path):
                                os.unlink(tmp_path)
            
            problem_text = st.text_area(
                "Edit transcribed text",
                value=st.session_state.extracted_text,
                height=150
            )
            st.session_state.extracted_text = problem_text
    
    # Solve button
    if st.button("🔍 Solve Problem", type="primary", use_container_width=True):
        if not problem_text.strip():
            st.error("Please enter a problem first")
        else:
            result = process_problem(problem_text)
            st.session_state.solution = result

with col2:
    st.header("Agent Trace")
    
    if st.session_state.agent_trace:
        for i, trace in enumerate(st.session_state.agent_trace):
            with st.expander(f"{trace['agent']} - {trace['status']}"):
                if trace['confidence'] > 0:
                    st.metric("Confidence", f"{trace['confidence']:.2%}")
                st.json(trace['data'])
    else:
        st.info("No trace yet. Solve a problem to see agent activity.")

# Display results
if st.session_state.solution:
    st.divider()
    
    sol = st.session_state.solution
    
    # Solution section
    col_sol1, col_sol2 = st.columns([2, 1])
    
    with col_sol1:
        st.header("📝 Solution")
        st.subheader("Answer")
        st.write(sol['solution'].get('answer', 'N/A'))
        
        st.subheader("Step-by-Step Solution")
        steps = sol['solution'].get('solution_steps', [])
        for i, step in enumerate(steps, 1):
            st.write(f"**Step {i}:** {step}")
    
    with col_sol2:
        st.header("✅ Verification")
        ver = sol['verification']
        is_correct = ver.get('is_correct', False)
        confidence = ver.get('confidence', 0.0)
        
        if is_correct:
            st.success(f"✓ Correct (confidence: {confidence:.2%})")
        else:
            st.error(f"✗ Issues found (confidence: {confidence:.2%})")
            issues = ver.get('issues', [])
            if issues:
                st.write("Issues:")
                for issue in issues:
                    st.write(f"- {issue}")
    
    # Explanation section
    st.header("💡 Explanation")
    exp = sol['explanation']
    st.write(exp.get('explanation_text', 'No explanation available'))
    
    key_concepts = exp.get('key_concepts', [])
    if key_concepts:
        st.subheader("Key Concepts")
        for concept in key_concepts:
            st.write(f"- {concept}")
    
    tips = exp.get('tips', [])
    if tips:
        st.subheader("Tips & Pitfalls")
        for tip in tips:
            st.write(f"- {tip}")
    
    # RAG Context
    if st.session_state.rag_context:
        st.header("📚 Retrieved Knowledge")
        for i, ctx in enumerate(st.session_state.rag_context[:3], 1):
            with st.expander(f"Knowledge {i} (similarity: {ctx.get('similarity', 0):.2%})"):
                st.write(ctx.get('text', ''))
                st.caption(f"Category: {ctx.get('category', 'unknown')}")
    
    # Feedback section
    st.divider()
    st.header("💬 Feedback")
    
    feedback_col1, feedback_col2 = st.columns(2)
    
    with feedback_col1:
        if st.button("✓ Correct", use_container_width=True):
            components['memory'].store_feedback(
                solution_id=sol['solution_id'],
                is_correct=True
            )
            st.success("Thank you for your feedback!")
    
    with feedback_col2:
        if st.button("✗ Incorrect", use_container_width=True):
            comment = st.text_input("Please provide correction or comment")
            if st.button("Submit Feedback"):
                components['memory'].store_feedback(
                    solution_id=sol['solution_id'],
                    is_correct=False,
                    comment=comment
                )
                st.success("Thank you for your feedback!")

