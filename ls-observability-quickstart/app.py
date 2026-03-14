from openai import OpenAI
from langsmith.wrappers import wrap_openai

# Your scenario (Azure OpenAI)
from openai import AzureOpenAI

import openai
openai.verify_ssl_certs = False

client = AzureOpenAI(
    api_key="",
    api_version="2024-10-21",
     azure_endpoint="",
    #azure_endpoint=""
)
def retriever(query: str):
    # Minimal example retriever
    return ["Harrison worked at Kensho"]

# OpenAI client call (no wrapping yet)
#client = OpenAI()

client = wrap_openai(client)  # log traces by wrapping the model calls

def rag(question: str) -> str:
    docs = retriever(question)
    system_message = (
        "Answer the user's question using only the provided information below:\n"
        + "\n".join(docs)
    )

    # This call is not traced yet
    resp = client.chat.completions.create(
        model="gpt-4.1-nano",
        messages=[
            {"role": "system", "content": system_message},
            {"role": "user", "content": question},
        ],
    )
    return resp.choices[0].message.content

if __name__ == "__main__":
    print(rag("Where did Harrison work?"))