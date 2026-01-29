import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o")

class SpecialistAgent:
    def __init__(self):
        self.client = None
        if OPENAI_API_KEY:
            from openai import OpenAI
            self.client = OpenAI(api_key=OPENAI_API_KEY)

    def process(self, query: str, context: str) -> str:
        """
        Synthesizes the final answer based on context.
        """
        print(f"\n[Specialist] Synthesizing answer...")
        
        if not self.client:
            print("[Specialist] Warning: No LLM client available (OPENAI_API_KEY missing). Returning raw context.")
            return f"**Dry Run Mode (No API Key)**\n\nQuery: {query}\n\nContext Retrieved:\n{context}\n\n(Install an API Key for synthesis)"

        system_prompt = """You are a Specialist Agent. Your task is to answer the user's question explicitly and only based on the provided Context.
        
        Rules:
        1. If the context contains the answer, provide a clear, concise technical response.
        2. Use inline citations [DocName] if possible to reference the source.
        3. If the context does NOT contain the answer, state that you do not have enough information in the provided knowledge base.
        4. Do NOT use outside knowledge or hallucinate.
        """
        
        user_message = f"""
        User Question: {query}
        
        Retrieved Context:
        {context}
        """
        
        try:
            response = self.client.chat.completions.create(
                model=LLM_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.2
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error in synthesis: {e}"
