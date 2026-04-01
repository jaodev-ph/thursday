
class UsageQA:
    def __init__(self, llm=None, temperature=0):
        self.llm = llm
        self.temperature = temperature
        self.retriever = llm.embedder().as_retriever(search_kwargs={"k": 5})

    def query(self, question: str):
        return self.agent.invoke({"input": question})