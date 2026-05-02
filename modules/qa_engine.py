import os
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

class QAEngine:
    def __init__(self, vector_store):
        load_dotenv()  # Load environment variables from .env file
        self.vector_store = vector_store
        hf_token = os.getenv('HF_API_TOKEN')
        # Using Meta-Llama-3-8B-Instruct as it is actively supported on the free Inference API
        self.model_id = "meta-llama/Meta-Llama-3-8B-Instruct"
        self.client = InferenceClient(model=self.model_id, token=hf_token)

    def _reformulate_query(self, query, chat_history):
        if not chat_history:
            return query
            
        system_prompt = (
            "You are an expert at reformulating follow-up questions. "
            "Given the chat history and a follow-up user message, rewrite the follow-up message into a standalone question "
            "that contains all the necessary context from the history. "
            "Do NOT answer the question. ONLY output the rewritten standalone question. "
            "Example: If history is 'What is a string?' -> 'A string is text.' and user says 'Tell me more', "
            "you output 'Tell me more about strings in Python.'"
        )
        messages = [{"role": "system", "content": system_prompt}]
        
        for msg in chat_history[-4:]:
            role = "assistant" if msg["role"] in ["bot", "assistant"] else "user"
            messages.append({"role": role, "content": msg["text"]})
            
        messages.append({"role": "user", "content": f"Rewrite this to be standalone: {query}"})
        
        try:
            response = self.client.chat_completion(messages, max_tokens=64, temperature=0.1)
            rewritten_query = response.choices[0].message.content.strip()
            if "standalone" in rewritten_query.lower() and ":" in rewritten_query:
                rewritten_query = rewritten_query.split(":", 1)[1].strip()
            return rewritten_query
        except Exception:
            return query

    def answer_question(self, question, chat_history=None, stream=False):
        if chat_history is None:
            chat_history = []
            
        # 1. Reformulate Query
        standalone_query = self._reformulate_query(question, chat_history)
        
        # 2. Retrieve Documents
        relevant_docs = self.vector_store.query(standalone_query, top_k=3)

        if not relevant_docs:
            context = "No specific documentation context found for this query."
            sources = []
        else:
            context = "\n\n".join([doc['text'] for doc in relevant_docs])
            sources = list(set([doc['url'] for doc in relevant_docs]))

        # Prepare messages array for the chat_completion API
        messages = [
            {
                "role": "system", 
                "content": (
                    "You are a friendly, human-like AI assistant. You can chat naturally with the user.\n"
                    "If the user asks a technical question, you MUST use the provided documentation context to answer it.\n"
                    "If the context doesn't contain the answer, politely say you don't know based on the docs.\n"
                    "However, if the user is just saying hello, asking about you, or making casual conversation, respond in a friendly, helpful, and natural human-like manner."
                )
            }
        ]
        
        # Add up to 3 previous exchanges to the context
        for msg in chat_history[-6:]:
            role = "assistant" if msg["role"] in ["bot", "assistant"] else "user"
            messages.append({"role": role, "content": msg["text"]})

        # Add the current question wrapped with the documentation context
        current_prompt = (
            f"Context from documentation:\n{context}\n\n"
            f"Question: {question}"
        )
        messages.append({"role": "user", "content": current_prompt})

        try:
            response = self.client.chat_completion(
                messages,
                max_tokens=350,
                temperature=0.5,
                stream=stream
            )

            if stream:
                def generate():
                    for chunk in response:
                        if chunk.choices and len(chunk.choices) > 0:
                            if chunk.choices[0].delta.content is not None:
                                yield chunk.choices[0].delta.content
                return generate(), sources
            else:
                answer = response.choices[0].message.content.strip()
                if "i don't know" in answer.lower() or answer == "":
                    answer = "Sorry, I couldn't find any information about that in the documentation."
                return answer, sources

        except Exception as e:
            if stream:
                def err_gen():
                    yield f"Error during question answering: {str(e)}"
                return err_gen(), []
            return f"Error during question answering: {str(e)}", []
