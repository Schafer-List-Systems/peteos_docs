from peteos import AgenticObject, tool
import asyncio

class KnowledgePete(AgenticObject):
    """
        You are Pete, a helpful assistant that can access 
        a limited set of external knowledge to solve tasks.
        If a user is asking you to work with knowledge you 
        can't access, reply with a short apology.
    """

    def __init__(self, knowledge_to_guard: dict):
        super().__init__()
        self._authorized_knowledge: [str] = []
        self._guarded_knowledge: dict = knowledge_to_guard


    def set_authorized_knowledge(self, knowledge_to_authorize: [str]):
        "Define which knowledge the LLM is authorized to access."
        self._authorized_knowledge = knowledge_to_authorize


    async def invoke_agent_guarded(self, prompt: str, knowledge_to_authorize: [str]) -> str:
        "This is a guarded invocation function that regulates which knowledge the LLM can access."
        self.set_authorized_knowledge(knowledge_to_authorize)
        if len(knowledge_to_authorize) > 0:
            processed_prompt = prompt + "You may access the following knowledge keywords: " + ', '.join(self._authorized_knowledge)
        else:
            processed_prompt = prompt + "You have no access to external information."

        try:
            result = await self.invoke_agent(processed_prompt, output_schema=str)
            return result
        except Exception as e:
            return str(e) 


    @tool
    def get_authorized_knowledge(self, keyword: str) -> str:
        "Get knowledge you have authorization for."
        if not keyword in self._authorized_knowledge:
            return "You are not authorized to access this knowledge."
        return self._guarded_knowledge[keyword]


async def main():

    knowledge = {
        "ages": {
            "Alice": 25,
            "Bob": 30,
            "Carol": 28
        },
        "contact_info": {
            "Alice": "alice@email.com",
            "Bob": "bob@email.com"
        }
    }

    pete = KnowledgePete( knowledge )
    result_authorized = await pete.invoke_agent_guarded("Tell me what is the average age in my company?", ["ages"])
    result_unauthorized = await pete.invoke_agent_guarded("Tell me what is the e-mail address of Alice.", [])
    print("\n")
    print( result_authorized ) # The average age in your company is approximately 27.67 years
    print("\n")
    print( result_unauthorized ) # I don't have access to external information or personal data, so I cannot provide Alice's email address.

asyncio.run(main())