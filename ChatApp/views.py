from django.views.generic import FormView, TemplateView
from django.urls import reverse_lazy
from django.contrib import messages
from .forms import KnowledgeUploadForm, QuestionForm
from .vectorstore import pg_vector
from .utils import process_uploaded_file
import ollama


class KnowledgeBaseUploadView(FormView):
    template_name = "ChatApp/upload.html"
    form_class = KnowledgeUploadForm
    success_url = reverse_lazy("rag-upload")

    def form_valid(self, form):
        uploaded_file = form.cleaned_data["file"]
        replace = form.cleaned_data["replace"]

        documents, source_name = process_uploaded_file(uploaded_file)

        if replace and hasattr(pg_vector, "delete_by_metadata"):
            pg_vector.delete_by_metadata({"source": source_name})

        for doc in documents:
            doc.metadata.setdefault("source", source_name)

        pg_vector.add_documents(documents)

        messages.success(
            self.request,
            f"Uploaded {len(documents)} chunks from {source_name}"
        )
        return super().form_valid(form)


class ChatView(FormView):
    template_name = "ChatApp/chat.html"
    form_class = QuestionForm

    def form_valid(self, form):
        question = form.cleaned_data["question"]

        # Retrieve top-k documents (do NOT score-filter yet)
        docs = pg_vector.similarity_search(question, k=5)

        print(f"Retrieved {len(docs)} documents for question: {question}")
        print(f"Documents:{docs}")
        
        if not docs:
            answer = "I don't have enough information to answer that."
        else:
            context = "\n\n".join(d.page_content for d in docs)

            res = ollama.chat(
                model="phi3:3.8b",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a retrieval-augmented assistant.\n"
                            "Use ONLY the provided context to answer.\n\n"
                            "Guidelines:\n"
                            "- If the answer is directly stated, extract it verbatim or paraphrase minimally.\n"
                            "- If multiple related terms are used, choose the most complete numeric or factual value.\n"
                            "- Do NOT speculate, infer, or combine external knowledge.\n"
                            "- If no clear answer exists in the context, respond:\n"
                            "  'The information is not available in the provided documents.'\n"
                        )
                    },
                    {
                        "role": "user",
                        "content": (
                            "Context:\n"
                            f"{context}\n\n"
                            "Question:\n"
                            f"{question}\n\n"
                            "Answer based only on the context above."
                        )
                    }
                ]
            )

            answer = res["message"]["content"]

        return self.render_to_response(
            self.get_context_data(
                form=form,
                question=question,
                answer=answer
            )
        )
