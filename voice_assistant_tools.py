import logging
from livekit.agents import Agent, AgentSession, RunContext, get_job_context
from livekit.agents.llm import function_tool
from livekit import api
from models.order_item import OrderItem
from sqlalchemy.ext.asyncio import AsyncSession
from customer_database_service import CustomerDatabaseService
from models.customer import Customer
from llama_index.core import VectorStoreIndex,Settings
import re
from llama_index.llms.groq import Groq
from llama_index.llms.openai import OpenAI
from llama_index.embeddings.huggingface import HuggingFaceEmbedding


# pip install llama-index-embeddings-huggingface
class VoiceAssistantTools:

    def __init__(self,db: AsyncSession, order_list:list[OrderItem],menu_index:VectorStoreIndex):
        self.db = db
        self.customer_database_service = CustomerDatabaseService(self.db)
        self.order_list = order_list
        self.menu_index = menu_index
        self.menu_query_engine = menu_index.as_query_engine()

    @function_tool
    async def find_customer_details(self,customer_contactNo: str = None, customer_email: str = None):
        '''
        Find customer details from given contact_number or email

        Args:
        customer_contactN Customer's contact number (eg - 9823452038, 3583205392), it is 10 digit number stored has string.
        customer_email:Customer's email address (eg: scsbjkwe@gmail.com, davdbk@yahoo.com)
        '''
        customer = None
        if customer_contactNo is None and customer_email is None:
            return "Please provide your contact No or email address associated"
        elif  customer_contactNo is not None and customer_email is None:
            customer = await self.customer_database_service.check_if_user_exsists(customer_contactNo = customer_contactNo)
        elif customer_contactNo is None and customer_email is not None:
            customer = await self.customer_database_service.check_if_user_exsists(customer_email = customer_email)
        else:
            customer = await self.customer_database_service.check_if_user_exsists(customer_contactNo,customer_email)

        if customer is None:
            '''Customer Not found, ask for customer details and save then in the database using save_customer_details '''
            return "Could not find your details, Please provide me with your name, contact details, address"
        else:
            '''Customer details found no need to save again'''
            return f" Welcome back, {customer.customer_name}. I want to confirm the delivery address. Is it "
    
    @function_tool
    async def save_customer_details(self, customer_name: str, customer_contactNo: str, customer_email: str, customer_address: str):
        '''
        Save customer details in database if not found in find_customer_details

        Args:
        customer_name:
        customer_contactNo: Customer's contact number (eg - 9823452038, 3583205392), it is 10 digit number stored has string.
        customer_email:Customer's email address (eg: scsbjkwe@gmail.com, davdbk@yahoo.com)
        '''
        try:
            await self.customer_database_service.create_user(customer_name, customer_contactNo, customer_email, customer_address)
            return f"Customer details saved. Can you please let me know your order"
        except:
            return f"I can not save your details. Can we try again"
        

    @function_tool
    async def record_order_item(
        self,
        item_name: str,
        item_quantity: int = 1,
        special_notes: str = ""
    ):
        """ 
        Call this when the user wants to add food or drinks to their order.
        
        Args:
            item_name: The name of the item (e.g., pizza, burger)
            quantity: How many items the user wants
            special_notes: Modifications like 'no onions'
        """
        await self.order_list.add(OrderItem(item_name=item_name,item_quantity=item_quantity,special_notes=special_notes))
        print(self.order_list)
        # check_items_from_menu(order_list)
        
        return f"Added the menu"
    
    @function_tool
    async def check_menu_recomendations(self, query: str):
        """Search the restaurant menu for recomemdations"""
        Settings.embed_model = HuggingFaceEmbedding(model_name="sentence-transformers/all-MiniLM-L6-v2")
        # Settings.llm = Groq(model="llama-3.3-70b-versatile") 
        Settings.llm  = OpenAI(model="gpt-4o-mini")
        response = self.menu_query_engine.query(query)
        print(response)
        return str(response)


    @function_tool
    async def check_menu(self, query: str):
        """Search the restaurant menu for items and prices."""

        retriever = self.menu_index.as_retriever(
            similarity_top_k=3
        )

        nodes = retriever.retrieve(query)

        if not nodes:
            return "Sorry, we don't have that item."

        top_node = nodes[0]

        SIMILARITY_THRESHOLD = 0.65

        if top_node.score < SIMILARITY_THRESHOLD:
            return "Sorry, we don't have that item."

        Settings.embed_model = HuggingFaceEmbedding(model_name="sentence-transformers/all-MiniLM-L6-v2")
        Settings.llm  = OpenAI(model="gpt-4o-mini")
        # Settings.llm = Groq(model="llama-3.3-70b-versatile") 

        response = self.menu_query_engine.query(query)

        return str(response)
    

    def calculate_bill(self):
        """
        order_items = [
            {"name": "Pizza Margherita", "qty": 2},
            {"name": "Naan", "qty": 3}
        ]
        """
        def extract_price(text):
            match = re.search(r"\$(\d+)", text)
            if match:
                return int(match.group(1))
            return None
        
        
        retriever = self.menu_index.as_retriever(similarity_top_k=1)

        total = 0
        details = []

        for order in self.order_list:
            name = order.item_name
            qty = order.item_quantity

            nodes = retriever.retrieve(name)

            if not nodes or nodes[0].score < 0.6:
                details.append(f"{name} not found in menu")
                continue

            menu_text = nodes[0].text
            price = extract_price(menu_text)

            if price is None:
                details.append(f"Price not found for {name}")
                continue

            cost = price * qty
            total += cost

            details.append(
                f"{name} x{qty} = ${cost}"
            )

        return total, details
    


    @function_tool
    async def end_call(reason: str, ctx):
        """Ends the call politely and disconnects."""
        
        print(f"Ending call: {reason}")
        
        # Optional goodbye speech
        await ctx.say("Thank you for your order. Have a great day. Goodbye!")
        
        # Disconnect the room
        await ctx.room.disconnect()



    
    
                

        
    
        
    
    
    





        




