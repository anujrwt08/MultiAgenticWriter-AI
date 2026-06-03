import os
import json
import requests
import subprocess
import traceback
from typing import TypedDict, List
from PySide6.QtCore import QThread, Signal
from parsers.file_parser import extract_text_from_files
from rag.vector_store import RAGSystem
from langgraph.graph import StateGraph, START, END

class AgentState(TypedDict):
    topic: str
    template: str
    files: list
    custom_instructions: str
    target_pages: int
    author_details: dict
    source_text: str
    outline: List[str]
    current_section_index: int
    draft_sections: List[str]
    current_draft: str
    feedback: str
    revision_count: int
    final_latex: str
    pdf_path: str
    tex_path: str

class GenerationWorker(QThread):
    status_update = Signal(str)
    progress_update = Signal(int)
    stream_update = Signal(str)
    finished = Signal(dict)

    def __init__(self, topic, template, files, custom_instructions, model="qwen2.5:14b", target_pages=5, author_details=None):
        super().__init__()
        self.model = model
        self.target_pages = target_pages
        
        # Determine the outline based on the template
        t_lower = template.lower()
        if t_lower == "ieee":
            outline = ["Abstract", "Introduction", "Related Work", "Methodology", "Experimental Results", "Conclusion"]
        elif t_lower == "acm":
            outline = ["Abstract", "Introduction", "Background & Related Work", "System Design", "Evaluation", "Conclusion"]
        elif t_lower == "springer":
            outline = ["Abstract", "Introduction", "Literature Review", "Proposed Model", "Results & Discussion", "Summary"]
        elif t_lower == "assignment":
            outline = ["Problem Statement", "Theoretical Background", "Solutions & Explanations", "Practical Verification", "Conclusion"]
        elif t_lower == "internship report":
            outline = ["Executive Summary", "Introduction & Objectives", "Company Profile & Structure", "Tasks Performed", "Key Learnings & Outcomes", "Conclusion"]
        else:
            outline = ["Abstract", "Introduction", "Literature Review", "Methodology", "Results and Findings", "Discussion", "Conclusion"]
            
        self.init_state = {
            "topic": topic,
            "template": template,
            "files": files,
            "custom_instructions": custom_instructions,
            "target_pages": target_pages,
            "author_details": author_details or {},
            "source_text": "",
            "outline": outline,
            "current_section_index": 0,
            "draft_sections": [],
            "current_draft": "",
            "feedback": "",
            "revision_count": 0,
            "final_latex": "",
            "pdf_path": "",
            "tex_path": ""
        }
        self.rag = RAGSystem()

    def call_local_llm(self, prompt, stream_output=True):
        import time
        max_retries = 3
        retry_delay = 5
        
        for attempt in range(max_retries):
            try:
                res = requests.post("http://localhost:11434/api/generate", json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": stream_output,
                    "options": {
                        "temperature": 0.2,
                        "num_ctx": 4096
                    }
                }, stream=stream_output, timeout=300)
                res.raise_for_status()
                
                full_text = ""
                if stream_output:
                    for line in res.iter_lines():
                        if line:
                            chunk = json.loads(line).get("response", "")
                            full_text += chunk
                            self.stream_update.emit(chunk)
                else:
                    full_text = res.json().get("response", "")
                    
                return full_text
            except (requests.exceptions.RequestException, json.JSONDecodeError, KeyError) as e:
                self.status_update.emit(f"⚠️ Ollama request failed (Attempt {attempt + 1}/{max_retries}): {str(e)}")
                if attempt < max_retries - 1:
                    # Notify UI that we are waiting to retry
                    self.stream_update.emit(f"\n\n% --- CONNECTION/ENGINE ERROR. RETRYING IN {retry_delay * (attempt + 1)} SECONDS ---\n\n")
                    time.sleep(retry_delay * (attempt + 1))
                else:
                    raise e

    def prepare_research(self, state: AgentState) -> AgentState:
        self.status_update.emit("Extracting text and building vector database...")
        self.progress_update.emit(5)
        source_text = extract_text_from_files(state["files"])
        self.rag.ingest_text(source_text)
        state["source_text"] = source_text
        return state

    def plan_outline(self, state: AgentState) -> AgentState:
        self.status_update.emit("📋 Planner Agent generating detailed outline...")
        self.progress_update.emit(8)
        
        target = state.get("target_pages", 5)
        if target <= 3:
            section_count = 5
        elif target <= 7:
            section_count = 7
        else:
            section_count = 10
            
        source_snippet = state.get("source_text", "")[:2000]
        
        prompt = f"""
        You are an expert academic research Planner. Generate a detailed, logical LaTeX document outline (sections or chapters) for a "{state['template']}" document on the topic "{state['topic']}".
        The target document length is {target} pages, so you should plan exactly {section_count} sections.
        
        CRITICAL OUTLINE PLANNING INSTRUCTIONS:
        - We have uploaded reference documents. An overview snippet of these documents is provided below.
        - You MUST align the outline with the actual topic, details, and contents of the uploaded reference documents.
        - Even if the user's requested topic ("{state['topic']}") is different or includes external terms, you should prioritize structuring the document around the actual facts and subject matter in the uploaded files. Do NOT plan sections on unrelated concepts.
        
        Overview snippet of uploaded files:
        {source_snippet}
        
        Output ONLY a valid JSON list of strings representing the section titles. Do NOT include formatting, markdown blocks (other than json), or text other than the JSON list.
        
        Example Output format:
        [
            "Abstract",
            "Introduction",
            "Literature Review",
            "Methodology",
            "Results",
            "Conclusion"
        ]
        """
        
        res = self.call_local_llm(prompt, stream_output=False)
        try:
            if "```json" in res:
                res_clean = res.split("```json")[1].split("```")[0].strip()
            elif "```" in res:
                res_clean = res.split("```")[1].split("```")[0].strip()
            else:
                res_clean = res.strip()
            
            outline = json.loads(res_clean)
            if isinstance(outline, list) and len(outline) > 0:
                state["outline"] = outline
                self.status_update.emit(f"📋 Outline Planner generated {len(outline)} custom sections.")
                return state
        except Exception as e:
            print("Failed to parse outline JSON, using default outline:", e)
            
        t_lower = state["template"].lower()
        if t_lower == "ieee":
            outline = ["Abstract", "Introduction", "Related Work", "Methodology", "Experimental Results", "Conclusion"]
        elif t_lower == "acm":
            outline = ["Abstract", "Introduction", "Background & Related Work", "System Design", "Evaluation", "Conclusion"]
        elif t_lower == "springer":
            outline = ["Abstract", "Introduction", "Literature Review", "Proposed Model", "Results & Discussion", "Summary"]
        elif t_lower == "assignment":
            outline = ["Problem Statement", "Theoretical Background", "Solutions & Explanations", "Practical Verification", "Conclusion"]
        elif t_lower == "internship report":
            outline = ["Executive Summary", "Introduction & Objectives", "Company Profile & Structure", "Tasks Performed", "Key Learnings & Outcomes", "Conclusion"]
        else:
            outline = ["Abstract", "Introduction", "Literature Review", "Methodology", "Results and Findings", "Discussion", "Conclusion"]
            
        state["outline"] = outline
        return state

    def write_section(self, state: AgentState) -> AgentState:
        section = state["outline"][state["current_section_index"]]
        
        progress = 10 + int(70 * (state["current_section_index"] / len(state["outline"])))
        self.progress_update.emit(progress)
        
        target = state.get("target_pages", 5)
        outline_len = len(state["outline"])
        word_target = int((target * 400) / outline_len)
        if word_target < 200:
            word_target = 200
            
        if state["feedback"]:
            self.status_update.emit(f"⚠️ Revising {section} (Attempt {state['revision_count']})...")
            self.stream_update.emit(f"\n\n% --- REVISING: FIXING SYNTAX ERRORS ---\n\n")
            
            prompt = f"""
            You previously generated invalid LaTeX code. Fix it based on the Reviewer's feedback.
            
            Reviewer Feedback:
            {state["feedback"]}
            
            Original Invalid Code:
            {state["current_draft"]}
            
            Output ONLY the corrected raw LaTeX for this section. Do NOT wrap it in markdown block quotes.
            """
        else:
            self.status_update.emit(f"Drafting section: {section}...")
            query = f"{state['topic']} {section}"
            context = self.rag.get_context(query, k=4)
            
            self.stream_update.emit(f"\n\n% ==========================================\n")
            self.stream_update.emit(f"% Generating: {section}\n")
            self.stream_update.emit(f"% ==========================================\n\n")
            
            t_lower = state["template"].lower()
            
            if section.lower() in ["abstract", "executive summary"]:
                if t_lower in ["ieee", "acm", "springer"]:
                    section_instr = f"Output ONLY the content wrapped inside \\begin{{abstract}} and \\end{{abstract}} (do NOT use \\section{{{section}}})."
                else:
                    section_instr = f"Output the content starting with \\section*{{{section}}}." if t_lower == "assignment" else f"Output the content starting with \\chapter*{{{section}}}."
            elif t_lower == "internship report":
                section_instr = f"Use \\chapter{{{section}}} to start the section."
            else:
                section_instr = f"Use \\section{{{section}}} to start the section."
                
            doc_type = "report" if t_lower == "internship report" else "assignment" if t_lower == "assignment" else "academic research paper"
            
            prompt = f"""
            You are writing a professional {doc_type} on the topic: "{state['topic']}".
            Additional Instructions: {state['custom_instructions']}
            
            Your ONLY task is to write the "{section}" section.
            Do NOT write the document class, preamble, or \\begin{{document}}. 
            {section_instr}
            Make it detailed, highly academic or professional, and write approximately {word_target} words for this specific section. Use multiple paragraphs.
            
            CRITICAL FACTUAL INTEGRITY INSTRUCTIONS:
            - If reference documents were uploaded (the context below is not empty), you MUST treat the retrieved context as the absolute ground truth.
            - Do NOT hallucinate facts, write wrong information, or mix external concepts if they are not present in the uploaded reference documents.
            - Stick strictly to the retrieved context. If the topic mentions concepts that are NOT in the context, do NOT invent them; focus strictly on presenting the facts from the uploaded context.
            
            Retrieved Context (Ground Truth):
            {context}
            """
        
        content = self.call_local_llm(prompt, stream_output=True)
        
        if "```latex" in content:
            content = content.split("```latex")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]
            
        state["current_draft"] = content.strip()
        return state

    def review_section(self, state: AgentState) -> AgentState:
        self.status_update.emit("🔍 Reviewer Agent checking LaTeX syntax...")
        
        prompt = f"""
        You are a strict LaTeX syntax checker. Analyze the following code for syntax errors.
        Look for: Unclosed environments (e.g., missing \\end{{itemize}}), missing braces, unescaped special characters (like & or $ used incorrectly in prose).
        Do NOT critique the academic content or writing style.
        
        LaTeX to review:
        {state['current_draft']}
        
        If there are syntax errors, describe EXACTLY what is broken so it can be fixed.
        If the LaTeX is 100% structurally valid, reply ONLY with the exact word: PASS
        """
        
        feedback = self.call_local_llm(prompt, stream_output=False)
        
        if "PASS" in feedback.strip().upper():
            self.status_update.emit("✅ Review passed! No syntax errors detected.")
            state["draft_sections"].append(state["current_draft"])
            state["current_section_index"] += 1
            state["feedback"] = ""
            state["revision_count"] = 0
            state["current_draft"] = ""
        else:
            self.status_update.emit("❌ Syntax error detected. Sending back to Drafter...")
            self.stream_update.emit(f"\n\n% REVIEWER FEEDBACK:\n% {feedback}\n\n")
            state["feedback"] = feedback
            state["revision_count"] += 1
            
        return state

    def compile_document(self, state: AgentState) -> AgentState:
        self.status_update.emit("Stitching sections and compiling PDF...")
        self.progress_update.emit(90)
        
        body = "\n\n".join(state["draft_sections"])
        template = state["template"].lower()
        topic = state["topic"]
        
        # Extract author details
        author_info = state.get("author_details", {})
        a_name = author_info.get("name") or "Student Intern"
        a_inst = author_info.get("institution") or "University of Technology"
        a_dept = author_info.get("department") or "Department of Computer Science"
        a_email = author_info.get("email") or "student@university.edu"
        
        m_name = author_info.get("mentor_name") or ""
        m_email = author_info.get("mentor_email") or ""
        
        if template == "ieee":
            # Build first author block lines
            a_lines = [f"\\IEEEauthorblockN{{{a_name}}}"]
            a_aff_lines = []
            if a_dept:
                a_aff_lines.append(a_dept)
            if a_inst:
                a_aff_lines.append(a_inst)
            if a_email:
                a_aff_lines.append(a_email)
            if a_aff_lines:
                joined_aff = ' \\\\\\\\\n    '.join(a_aff_lines)
                a_lines.append(f"\\IEEEauthorblockA{{{joined_aff}}}")
            first_author_block = "\n    ".join(a_lines)
            
            if m_name:
                m_lines = [f"\\IEEEauthorblockN{{{m_name}}}"]
                m_aff_lines = []
                if a_dept:
                    m_aff_lines.append(a_dept)
                if a_inst:
                    m_aff_lines.append(a_inst)
                if m_email:
                    m_aff_lines.append(m_email)
                if m_aff_lines:
                    joined_m_aff = ' \\\\\\\\\n    '.join(m_aff_lines)
                    m_lines.append(f"\\IEEEauthorblockA{{{joined_m_aff}}}")
                second_author_block = "\n    ".join(m_lines)
                
                author_latex = f"""\\author{{
    {first_author_block}
    \\and
    {second_author_block}
}}"""
            else:
                author_latex = f"""\\author{{
    {first_author_block}
}}"""
                
            final_latex = f"""\\documentclass[conference]{{IEEEtran}}
\\usepackage{{cite}}
\\usepackage{{amsmath,amssymb,amsfonts}}
\\usepackage{{algorithmic}}
\\usepackage{{graphicx}}
\\usepackage{{textcomp}}
\\usepackage{{xcolor}}
\\usepackage{{hyperref}}
\\title{{{topic}}}
{author_latex}
\\begin{{document}}
\\maketitle

{body}

\\end{{document}}"""
        elif template == "acm":
            acm_author_block = f"\\author{{{a_name}}}\n"
            if a_email:
                acm_author_block += f"\\email{{{a_email}}}\n"
            
            aff_lines = []
            if a_dept:
                aff_lines.append(f"    \\department{{{a_dept}}}")
            if a_inst:
                aff_lines.append(f"    \\institution{{{a_inst}}}")
            aff_lines.append("    \\country{USA}")
            if aff_lines:
                acm_author_block += f"\\affiliation{{\n" + "\n".join(aff_lines) + "\n}\n"
                
            if m_name:
                acm_author_block += f"\n\\author{{{m_name}}}\n"
                if m_email:
                    acm_author_block += f"\\email{{{m_email}}}\n"
                if aff_lines:
                    acm_author_block += f"\\affiliation{{\n" + "\n".join(aff_lines) + "\n}\n"
                    
            final_latex = f"""\\documentclass[sigconf]{{acmart}}
\\usepackage{{amsmath, amssymb, graphicx, hyperref}}
\\title{{{topic}}}
{acm_author_block}
\\begin{{document}}
\\maketitle

{body}

\\end{{document}}"""
        elif template == "assignment":
            assign_author = a_name
            dept_inst_email = []
            if a_dept:
                dept_inst_email.append(a_dept)
            if a_inst:
                dept_inst_email.append(a_inst)
            if a_email:
                dept_inst_email.append(f"\\texttt{{{a_email}}}")
            if dept_inst_email:
                assign_author += f"\\\\ \\large {', '.join(dept_inst_email)}"
                
            final_latex = f"""\\documentclass[12pt]{{article}}
\\usepackage[margin=1in]{{geometry}}
\\usepackage{{amsmath, amssymb, graphicx, hyperref}}
\\title{{Assignment: {topic}}}
\\author{{{assign_author}}}
\\date{{\\today}}
\\begin{{document}}
\\maketitle

{body}

\\end{{document}}"""
        elif template == "internship report":
            dept_inst_lines = []
            if a_dept:
                dept_inst_lines.append(a_dept)
            if a_inst:
                dept_inst_lines.append(a_inst)
            dept_inst_str = " \\\\ ".join(dept_inst_lines)
            
            mentor_line = ""
            if m_name:
                mentor_line = f"\\vspace{{0.5cm}}\n    {{\\large\\bfseries Academic Mentor: {m_name}\\par}}"
            
            final_latex = f"""\\documentclass[12pt]{{report}}
\\usepackage[margin=1in]{{geometry}}
\\usepackage{{amsmath, amssymb, graphicx, hyperref}}
\\begin{{document}}
\\begin{{titlepage}}
    \\centering
    \\vspace*{{2cm}}
    {{\\huge\\bfseries Internship Report on\\\\ [1ex] {topic}\\par}}
    \\vspace{{2cm}}
    {{\\large Submitted in partial fulfillment of the requirements for the degree\\par}}
    \\vspace{{2cm}}
    {{\\large\\bfseries Submitted By: {a_name}\\par}}
    {mentor_line}
    \\vspace{{2cm}}
    {{\\large {dept_inst_str}\\par}}
    \\vfill
    {{\\large \\today\\par}}
\\end{{titlepage}}
\\tableofcontents
\\newpage

{body}

\\end{{document}}"""
        else: # Springer or Default
            springer_author = a_name
            dept_inst_email = []
            if a_dept:
                dept_inst_email.append(a_dept)
            if a_inst:
                dept_inst_email.append(a_inst)
            if a_email:
                dept_inst_email.append(f"\\texttt{{{a_email}}}")
            if dept_inst_email:
                springer_author += f"\\\\ \\large {', '.join(dept_inst_email)}"
                
            final_latex = f"""\\documentclass{{article}}
\\usepackage{{amsmath, amssymb, graphicx, hyperref}}
\\title{{{topic}}}
\\author{{{springer_author}}}
\\date{{\\today}}
\\begin{{document}}
\\maketitle

{body}

\\end{{document}}"""

        state["final_latex"] = final_latex
        
        output_dir = os.path.abspath("output")
        os.makedirs(output_dir, exist_ok=True)
        tex_path = os.path.join(output_dir, "paper.tex")
        pdf_path = os.path.join(output_dir, "paper.pdf")
        
        with open(tex_path, "w", encoding="utf-8") as f:
            f.write(final_latex)
            
        try:
            subprocess.run(["pdflatex", "-interaction=nonstopmode", "-output-directory", output_dir, tex_path], capture_output=True, text=True, check=True)
            state["pdf_path"] = pdf_path
        except Exception as e:
            self.status_update.emit(f"LaTeX Compilation Warning: {str(e)}")
            state["pdf_path"] = None
            
        state["tex_path"] = tex_path
        return state

    def route_after_review(self, state: AgentState):
        if state["feedback"] != "" and state["revision_count"] < 3:
            return "write_section"
        
        if state["current_section_index"] < len(state["outline"]):
            return "write_section"
            
        return "compile_document" 

    def run(self):
        try:
            workflow = StateGraph(AgentState)
            
            workflow.add_node("prepare", self.prepare_research)
            workflow.add_node("plan_outline", self.plan_outline)
            workflow.add_node("write_section", self.write_section)
            workflow.add_node("review_section", self.review_section)
            workflow.add_node("compile_document", self.compile_document)
            
            workflow.add_edge(START, "prepare")
            workflow.add_edge("prepare", "plan_outline")
            workflow.add_edge("plan_outline", "write_section")
            workflow.add_edge("write_section", "review_section")
            workflow.add_conditional_edges("review_section", self.route_after_review)
            workflow.add_edge("compile_document", END)
            
            app = workflow.compile()
            final_state = app.invoke(self.init_state)
            
            self.progress_update.emit(100)
            self.status_update.emit("Process completed.")
            self.finished.emit({"tex": final_state["tex_path"], "pdf": final_state["pdf_path"]})

        except Exception as e:
            error_trace = traceback.format_exc()
            self.status_update.emit(f"❌ PIPELINE FAILED: {str(e)}")
            print(error_trace)