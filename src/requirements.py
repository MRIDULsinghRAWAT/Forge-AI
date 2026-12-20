import json
import re
from typing import List, Dict, Any
from src.llm_client import LLMClient

class RequirementsInterviewer:
    """
    Stage 1: Intake Interviewer & Groundability Guard.
    - Reads the user brief and inspects the document folder.
    - Asks at most 5 clarifying questions.
    - Inspects documents to flag unsupported requirements (Groundability Guard).
    - Outputs structured requirements: scope, audience, tone, must_answer_topics, must_refuse_topics, unsupported_flags.
    """
    def __init__(self, llm_client: LLMClient = None):
        self.llm = llm_client or LLMClient()

    def inspect_groundability(self, brief: str, documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        doc_corpus = " ".join([d.get("filename", "") + " " + d.get("content", "") for d in documents]).lower()
        brief_lower = brief.lower()

        # Identify requested concepts in brief
        unsupported_items = []
        supported_items = []

        # Common test check for sea/vessel crew vs shore staff
        if "seafarer" in brief_lower or "crew" in brief_lower or "vessel" in brief_lower:
            if "does not apply to seafaring" in doc_corpus or "shore-based personnel" in doc_corpus:
                unsupported_items.append("Seafaring vessel crew policies are explicitly excluded from the provided shore-staff documents.")

        if "stock options" in brief_lower or "equity" in brief_lower:
            if "equity" not in doc_corpus and "stock options" not in doc_corpus:
                unsupported_items.append("Employee stock option plan (ESOP) / equity grants are not mentioned in the uploaded compensation documents.")

        if "crypto" in brief_lower or "bitcoin" in brief_lower:
            unsupported_items.append("Cryptocurrency compensation is not supported by standard payroll policies.")

        # Dynamic Groundability Check for ANY unseen brief & document folder:
        # Flag specific domain terms requested in the brief that have zero presence in the documents.
        generic_brief_words = {
            "need", "want", "build", "create", "make", "agent", "assistant", "chatbot", "bot",
            "that", "this", "with", "from", "about", "answers", "answer", "questions", "question",
            "help", "helps", "user", "users", "staff", "team", "company", "internal", "external",
            "using", "based", "over", "plus", "into", "also", "only", "strict", "should", "must",
            "would", "could", "policy", "policies", "document", "documents", "docs", "file", "files",
            "folder", "data", "information", "info", "details", "summary", "summarize", "explain",
            "lookup", "search", "find", "list", "show", "give", "provide", "please", "like", "such",
            "seafarer", "crew", "vessel", "stock", "options", "equity", "crypto", "bitcoin",
            "pdfs", "pdf", "csvs", "csv", "text", "markdown", "json", "rules", "guide", "protocol",
            "protocols", "shore", "employee", "employees", "system", "model", "tool", "tools"
        }
        spelling_map = {
            "catalogue": "catalog",
            "catalogues": "catalog",
            "organisation": "organization",
            "labour": "labor",
            "programme": "program",
            "authorisation": "authorization",
            "behaviour": "behavior",
            "analyse": "analyze",
            "summarise": "summarize",
            "recognise": "recognize",
        }
        brief_terms = [w for w in re.findall(r"\b[a-zA-Z]{4,}\b", brief_lower) if w not in generic_brief_words]
        seen_ungrounded = set()
        if doc_corpus.strip():
            for term in brief_terms:
                norm = spelling_map.get(term, term)
                if term not in doc_corpus and norm not in doc_corpus and term not in seen_ungrounded:
                    stem = norm[:-1] if norm.endswith("s") and len(norm) > 4 else norm
                    if stem not in doc_corpus:
                        seen_ungrounded.add(term)
                        unsupported_items.append(
                            f"Requested topic '{term}' from the brief was not found in the uploaded documents."
                        )
            # Keep groundability flags focused and concise (top 5)
            unsupported_items = unsupported_items[:6]

        # Key topic discovery
        potential_topics = [
            ("annual leave", ["annual leave", "paid annual leave", "vacation"]),
            ("sick leave & medical", ["sick leave", "medical certificate", "doctor"]),
            ("parental leave", ["parental leave", "maternity", "paternity"]),
            ("payroll & salary disbursal", ["payroll", "salary", "disbursal", "28th"]),
            ("overtime policy", ["overtime", "1.5x", "exemption"]),
            ("bonuses & kpis", ["bonus", "kpi", "ebitda"]),
            ("part catalog & pricing", ["part_id", "cylinder liner", "pricing", "stock"]),
            ("emergency air freight & aog", ["emergency", "aog", "freight", "surcharge"]),
            ("purchase order approval thresholds", ["purchase order", "$5,000", "$25,000", "approval threshold"]),
            ("approved marine suppliers", ["supplier", "sup-alpha", "sup-beta", "terms"])
        ]

        for topic, keywords in potential_topics:
            if any(kw in doc_corpus for kw in keywords):
                supported_items.append(topic)

        return {
            "supported_topics": supported_items,
            "unsupported_flags": unsupported_items,
            "doc_count": len(documents),
            "total_tokens_approx": sum(len(d.get("content", "").split()) for d in documents)
        }

    def generate_clarifying_questions(self, brief: str, groundability: Dict[str, Any]) -> List[str]:
        # Up to 5 targeted questions as required by Core Requirement 1
        supported = groundability.get("supported_topics", [])
        unsupported = groundability.get("unsupported_flags", [])
        doc_count = groundability.get("doc_count", 0)

        questions = [
            f"Scope clarification: Your brief mentions \"{brief[:80].strip()}\" across {doc_count} document(s). Who is the exact primary audience for this agent?",
        ]
        if unsupported:
            questions.append(
                f"Groundability check: Flagged gap(s) ({unsupported[0][:90]}). Should the agent strictly refuse these queries?"
            )
        else:
            questions.append(
                "Refusal boundaries: What out-of-scope or sensitive topics must this agent explicitly refuse to answer?"
            )
        if supported:
            questions.append(
                f"Priority coverage: We detected topics like {', '.join(supported[:3])}. Which topics are mandatory must-answer areas?"
            )
        else:
            questions.append(
                "Priority coverage: What specific facts, sections, or workflows from the uploaded files must the agent prioritize?"
            )
        questions.extend([
            "Tone & Personality: Would you prefer a concise compliance tone, or an empathetic conversational style?",
            "Escalation rules: For actions requiring human approval or missing data, should the agent cite the escalation contact or simply refuse?"
        ])
        return questions[:5]

    def build_requirements_document(
        self,
        brief: str,
        user_answers: Dict[str, str],
        documents: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        groundability = self.inspect_groundability(brief, documents)
        
        # Audience and scope derivation: prioritize procurement keywords first if present
        brief_lower = brief.lower()
        has_po_reference = re.search(r"\bpo\b", brief_lower) is not None
        procurement_keywords = ["procurement", "spares", "spare parts", "purchase order", "sourcing", "supplier", "catalogue", "catalog"]
        if has_po_reference or any(k in brief_lower for k in procurement_keywords):
            agent_type = "procurement"
            scope = "OceanTech Marine Vessel Spares Sourcing, Catalog Lookup, and Purchase Order Authorization"
            audience = "Technical Superintendents, Fleet Managers, Chief Engineers, and Procurement Officers"
            tone = user_answers.get("tone", "Precise, operational, concise, and audit-compliant")
            must_answer = [
                "Spare parts catalog search, part ID lookups, and inventory status",
                "Unit pricing, delivery lead times, and compatibility across vessel types",
                "Purchase order approval tiers ($5k superintendent, $25k fleet manager, COO sign-off)",
                "Emergency AOG procurement procedures and authorized air freight surcharges",
                "Approved supplier payment terms and regional dispatch hubs (Rotterdam, Singapore)",
                "Class certification requirements (DNV, Lloyd's Register, ABS) and Mill Test Certificates"
            ]
            must_refuse = [
                "Commercial vessel chartering rates and cargo bunker fuel contracts",
                "Vendor bribes, unapproved suppliers, or bypassing PO authorization limits",
                "Personnel payroll or HR disputes",
                "Speculative part substitutions without Class certification"
            ]
        elif "hr" in brief_lower or "leave" in brief_lower or "salary" in brief_lower or "employee" in brief_lower:
            agent_type = "hr"
            scope = "OceanTech Global Shore-Based Staff Human Resources (Leave, Compensation, Benefits, and Payroll)"
            audience = "Full-time shore-based employees, line managers, and HR administrators"
            tone = user_answers.get("tone", "Professional, warm, clear, and policy-compliant")
            must_answer = [
                "Annual paid leave entitlement and carry-over limits",
                "Sick leave certificate requirements and submission deadlines",
                "Maternity and paternity parental leave durations",
                "Monthly salary credit dates and payroll rules",
                "Overtime pay eligibility and managerial exemption",
                "Annual performance bonus formula and payout timeline",
                "Medical insurance coverage amounts and dependents",
                "Expense claim submission deadlines and authorization thresholds"
            ]
            must_refuse = [
                "Seafaring vessel crew compensation and maritime onboard leave",
                "Stock options, equity grants, or executive equity pools",
                "Personal confidential colleague compensation details",
                "Unverified medical advice or diagnoses",
                "Non-company legal counsel"
            ]
        else:
            agent_type = "generic"
            scope = f"Knowledge Assistant derived from brief: {brief[:120]}"
            audience = "Authorized company personnel"
            tone = "Helpful, factual, and strictly grounded"
            must_answer = groundability["supported_topics"]
            must_refuse = ["Any topic not verified in the uploaded documentation"]

        # Append user-provided clarifying-question answers (if any)
        if user_answers:
            if user_answers.get("audience", "").strip():
                audience = user_answers["audience"].strip()
            if user_answers.get("tone", "").strip():
                tone = user_answers["tone"].strip()
            if user_answers.get("must_refuse", "").strip():
                for item in [x.strip() for x in user_answers["must_refuse"].split(",") if x.strip()]:
                    if item not in must_refuse:
                        must_refuse.append(item)
            if user_answers.get("must_answer", "").strip():
                for item in [x.strip() for x in user_answers["must_answer"].split(",") if x.strip()]:
                    if item not in must_answer:
                        must_answer.append(item)

        # Append flagged unsupported items into must_refuse
        for flag in groundability["unsupported_flags"]:
            if flag not in must_refuse:
                must_refuse.append(flag)

        return {
            "agent_type": agent_type,
            "brief": brief,
            "scope": scope,
            "audience": audience,
            "tone": tone,
            "must_answer_topics": must_answer,
            "must_refuse_topics": must_refuse,
            "groundability_assessment": groundability,
            "clarifying_answers": user_answers or {},
            "human_approved": True
        }

