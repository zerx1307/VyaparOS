import os
from langchain.chains import LLMChain
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.memory import ConversationBufferMemory
import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BusinessAdvisor:
    """AI-powered business advisor for providing insights and recommendations."""
    
    def __init__(self):
        # Initialize language model
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        
        # Create a fallback mechanism if API key is not available
        if self.openai_api_key:
            try:
                self.llm = ChatOpenAI(
                    api_key=self.openai_api_key,
                    temperature=0.7,
                    model="gpt-3.5-turbo"
                )
                self.ai_available = True
                logger.info("OpenAI LLM initialized successfully")
            except Exception as e:
                logger.error(f"Error initializing OpenAI LLM: {e}")
                self.ai_available = False
        else:
            logger.warning("OpenAI API key not found, AI insights will be limited")
            self.ai_available = False
        
        # Initialize chat memory store
        # Using the newer pattern for conversation memory
        try:
            from langchain_core.chat_history import BaseChatMessageHistory
            from langchain_community.chat_message_histories import ChatMessageHistory
            
            self.chat_history = ChatMessageHistory()
        except ImportError:
            # Fallback to older pattern if imports fail
            self.memory = ConversationBufferMemory(return_messages=True)
            logger.warning("Using deprecated ConversationBufferMemory - consider upgrading langchain")

        # Define business insight prompt template
        self.insight_prompt = PromptTemplate(
            input_variables=["business_data", "history"],
            template="""
            You are VyaparBot, an AI business advisor for small business owners.
            
            Based on the following business data, provide 3-5 actionable insights and recommendations:
            
            {business_data}
            
            Previous conversation history:
            {history}
            
            Provide clear, practical advice that will help the business owner improve their operations.
            Focus on inventory management, cash flow, customer relationships, and compliance.
            Keep your insights concise and easy to understand.
            """
        )
        
        # Create the insight generation chain using the newer RunnableSequence pattern
        if self.ai_available:
            try:
                # Modern LangChain pattern using LCEL (LangChain Expression Language)
                from langchain_core.runnables import RunnablePassthrough
                
                def get_history():
                    try:
                        return "\n".join([msg.content for msg in self.chat_history.messages])
                    except:
                        return ""
                
                self.insight_chain = {
                    "business_data": RunnablePassthrough(),
                    "history": lambda _: get_history()
                } | self.insight_prompt | self.llm
                
                logger.info("Using modern LangChain pattern with RunnableSequence")
            except ImportError:
                # Fallback to LLMChain if imports fail
                self.insight_chain = LLMChain(
                    llm=self.llm,
                    prompt=self.insight_prompt,
                    memory=self.memory,
                    verbose=True
                )
                logger.warning("Using deprecated LLMChain - consider upgrading langchain")
    
    def get_insights(self, user_id):
        """Generate business insights for a specific user."""
        try:
            # Get user's business data
            business_data = self._get_business_data(user_id)
            
            if not business_data or not self.ai_available:
                # Return default insights if we can't get data or AI is not available
                return self._get_default_insights(user_id)
            
            # Generate insights using LangChain - handle both old and new patterns
            try:
                # Try new pattern first (RunnableSequence)
                insights_response = self.insight_chain.invoke(business_data)
            except (AttributeError, TypeError):
                # Fall back to old pattern (LLMChain)
                history = ""
                if hasattr(self, 'memory') and hasattr(self.memory, 'buffer_as_str'):
                    history = self.memory.buffer_as_str
                elif hasattr(self, 'chat_history'):
                    try:
                        history = "\n".join([msg.content for msg in self.chat_history.messages])
                    except:
                        pass
                
                insights_response = self.insight_chain.predict(
                    business_data=business_data,
                    history=history
                )
            
            # Process the response into a list of insights
            insights_list = self._process_insights_response(insights_response)
            return insights_list
            
        except Exception as e:
            logger.error(f"Error generating insights: {e}")
            return self._get_default_insights(user_id)
    
    def _get_business_data(self, user_id):
        """
        Extract relevant business data for the user from the database.
        Returns data as a formatted string.
        """
        try:
            conn = sqlite3.connect('instance/vyapar.db')
            
            # Get recent sales data
            sales_query = """
                SELECT i.date, i.total, c.name as customer_name
                FROM invoice i
                JOIN customer c ON i.customer_id = c.id
                WHERE i.user_id = ?
                ORDER BY i.date DESC
                LIMIT 10
            """
            sales_df = pd.read_sql_query(sales_query, conn, params=(user_id,))
            
            # Get inventory data
            inventory_query = """
                SELECT name, current_stock, reorder_level, selling_price, purchase_price
                FROM product
                WHERE user_id = ?
                ORDER BY current_stock ASC
                LIMIT 10
            """
            inventory_df = pd.read_sql_query(inventory_query, conn, params=(user_id,))
            
            # Get pending payments
            payments_query = """
                SELECT i.invoice_number, i.date, i.total, c.name as customer_name
                FROM invoice i
                JOIN customer c ON i.customer_id = c.id
                WHERE i.user_id = ? AND i.status = 'pending'
                ORDER BY i.date ASC
            """
            payments_df = pd.read_sql_query(payments_query, conn, params=(user_id,))
            
            # Get upcoming expenses
            expenses_query = """
                SELECT date, amount, category, description
                FROM expense
                WHERE user_id = ?
                ORDER BY date DESC
                LIMIT 5
            """
            expenses_df = pd.read_sql_query(expenses_query, conn, params=(user_id,))
            
            # Format data as a string
            business_data = f"""
            RECENT SALES:
            {sales_df.to_string() if not sales_df.empty else "No recent sales data"}
            
            INVENTORY STATUS:
            {inventory_df.to_string() if not inventory_df.empty else "No inventory data"}
            
            PENDING PAYMENTS:
            {payments_df.to_string() if not payments_df.empty else "No pending payments"}
            
            RECENT EXPENSES:
            {expenses_df.to_string() if not expenses_df.empty else "No recent expense data"}
            """
            
            conn.close()
            return business_data
            
        except Exception as e:
            logger.error(f"Error fetching business data: {e}")
            return None
    
    def _process_insights_response(self, insights_response):
        """Process the raw insights response into a structured list."""
        try:
            # Split the response by newlines and filter out empty lines
            lines = [line.strip() for line in insights_response.split('\n') if line.strip()]
            
            # Extract insights (assuming they're numbered or bulleted)
            insights = []
            current_insight = ""
            
            for line in lines:
                # Check if this line starts a new insight
                if line[0].isdigit() and line[1] in [')', '.', ':'] or line[0] in ['-', '*', '•']:
                    # Save the previous insight if it exists
                    if current_insight:
                        insights.append(current_insight.strip())
                    # Start a new insight
                    current_insight = line
                else:
                    # Continue the current insight
                    current_insight += " " + line
            
            # Don't forget to add the last insight
            if current_insight:
                insights.append(current_insight.strip())
            
            # If we couldn't parse any insights, just return the whole response as a single insight
            if not insights:
                insights = [insights_response.strip()]
            
            return insights
        
        except Exception as e:
            logger.error(f"Error processing insights response: {e}")
            return [insights_response.strip()]
    
    def _get_default_insights(self, user_id):
        """Provide generic insights when AI isn't available."""
        return [
            "Consider reviewing your inventory levels and reordering low-stock items.",
            "Follow up on any overdue invoices to improve cash flow.",
            "Track your monthly expenses to identify cost-saving opportunities.",
            "Remember to prepare for upcoming GST filing deadlines.",
            "Engage with your repeat customers to encourage loyalty and referrals."
        ]
    
    def answer_question(self, user_id, question):
        """
        Answer a business-related question using the AI assistant.
        This is for the 'Vyapar Insights Bot' feature.
        """
        if not self.ai_available:
            return self._get_default_answer(question)
        
        try:
            # Get relevant business context
            business_data = self._get_business_data(user_id)
            
            # Create a question-answering prompt
            qa_prompt = PromptTemplate(
                input_variables=["question", "business_data", "history"],
                template="""
                You are VyaparBot, an AI assistant for small business owners in India.
                You help answer questions about business operations, GST compliance, accounting, 
                inventory management, and other business-related topics.
                
                Use the following business data to provide context to your answer:
                {business_data}
                
                Previous conversation history:
                {history}
                
                User's question: {question}
                
                Provide a helpful, clear, and practical answer. If you don't know something specific
                to the user's business, you can provide general advice but acknowledge the limitations.
                """
            )
            
            # Try to use modern LangChain pattern with fallback to old pattern
            try:
                # Modern LangChain pattern using LCEL
                from langchain_core.runnables import RunnablePassthrough
                
                def get_history():
                    try:
                        if hasattr(self, 'chat_history'):
                            return "\n".join([msg.content for msg in self.chat_history.messages])
                        elif hasattr(self, 'memory'):
                            return self.memory.buffer_as_str if hasattr(self.memory, 'buffer_as_str') else ""
                        return ""
                    except:
                        return ""
                
                # Store the question in chat history if using that pattern
                if hasattr(self, 'chat_history'):
                    from langchain_core.messages import HumanMessage
                    self.chat_history.add_message(HumanMessage(content=question))
                
                # Create a runnable sequence for QA
                qa_chain = {
                    "question": lambda x: x,
                    "business_data": lambda _: business_data if business_data else "No business data available",
                    "history": lambda _: get_history()
                } | qa_prompt | self.llm
                
                # Generate answer using the runnable chain
                answer = qa_chain.invoke(question)
                
                # Store the answer in chat history
                if hasattr(self, 'chat_history'):
                    from langchain_core.messages import AIMessage
                    self.chat_history.add_message(AIMessage(content=answer))
                    
            except (ImportError, AttributeError):
                # Fall back to old LLMChain pattern
                qa_chain = LLMChain(
                    llm=self.llm,
                    prompt=qa_prompt,
                    memory=self.memory,
                    verbose=True
                )
                
                # Generate answer using old pattern
                answer = qa_chain.predict(
                    question=question,
                    business_data=business_data if business_data else "No business data available",
                    history=self.memory.buffer_as_str if hasattr(self.memory, 'buffer_as_str') else ""
                )
            
            return answer
            
        except Exception as e:
            logger.error(f"Error answering question: {e}")
            return self._get_default_answer(question)
    
    def _get_default_answer(self, question):
        """Provide a generic answer when AI isn't available."""
        return f"I'm sorry, but I don't have enough information to answer your question about '{question}' at the moment. Please check our help resources or contact customer support."
