# app.py (enhanced interactive version)
import streamlit as st
import json
import requests
import time
import random
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="FinSmart AI - Personal Finance Assistant",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for enhanced UI
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Poppins', sans-serif;
    }
    
    .main-header {
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(135deg, #0066FF 0%, #00CCFF 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    
    .sub-header {
        font-size: 1.2rem;
        color: #6c757d;
        margin-bottom: 2rem;
    }
    
    .chat-container {
        background-color: #f8f9fa;
        border-radius: 15px;
        padding: 20px;
        height: 500px;
        overflow-y: auto;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        margin-bottom: 20px;
    }
    
    .user-message {
        background: linear-gradient(135deg, #0066FF 0%, #00CCFF 100%);
        color: white;
        border-radius: 15px 15px 0 15px;
        padding: 10px 15px;
        margin: 10px 0;
        max-width: 80%;
        margin-left: auto;
        text-align: right;
    }
    
    .bot-message {
        background-color: #e9ecef;
        color: #212529;
        border-radius: 15px 15px 15px 0;
        padding: 10px 15px;
        margin: 10px 0;
        max-width: 80%;
    }
    
    .message-timestamp {
        font-size: 0.7rem;
        color: #6c757d;
        margin-top: 5px;
    }
    
    .stButton button {
        background: linear-gradient(135deg, #0066FF 0%, #00CCFF 100%);
        color: white;
        border: none;
        border-radius: 20px;
        padding: 10px 20px;
        font-weight: 500;
    }
    
    .feature-card {
        background-color: white;
        border-radius: 15px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        height: 100%;
        transition: transform 0.3s ease;
    }
    
    .feature-card:hover {
        transform: translateY(-5px);
    }
    
    .feature-icon {
        font-size: 2.5rem;
        margin-bottom: 1rem;
    }
    
    .metric-card {
        background-color: white;
        border-radius: 15px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        text-align: center;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        background: linear-gradient(135deg, #0066FF 0%, #00CCFF 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: #6c757d;
    }
    
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #0066FF 0%, #00CCFF 100%);
        color: white;
    }
    
    .sidebar-title {
        font-size: 1.5rem;
        font-weight: 600;
        margin-bottom: 2rem;
    }
    
    .user-type-selector {
        margin-bottom: 2rem;
    }
    
    .input-box {
        border-radius: 20px;
        padding: 10px 15px;
        border: 1px solid #ced4da;
    }
    
    .quick-question {
        background-color: #e9ecef;
        border: 1px solid #dee2e6;
        border-radius: 10px;
        padding: 10px;
        margin: 5px 0;
        cursor: pointer;
        transition: all 0.2s;
    }
    
    .quick-question:hover {
        background-color: #dae0e5;
        transform: translateX(5px);
    }
</style>
""", unsafe_allow_html=True)

# Mock IBM Granite AI integration
class IBMGraniteAI:
    def __init__(self):
        self.user_profiles = {}
        self.conversation_states = {}
        
    def generate_response(self, user_input, user_type="student", user_id="default"):
        # Initialize conversation state if not exists
        if user_id not in self.conversation_states:
            self.conversation_states[user_id] = {
                "state": "greeting",
                "user_type": user_type,
                "collected_data": {}
            }
        
        state = self.conversation_states[user_id]["state"]
        collected_data = self.conversation_states[user_id]["collected_data"]
        
        # State machine for conversation flow
        if state == "greeting":
            self.conversation_states[user_id]["state"] = "ask_income"
            return f"Hello! I'm FinSmart AI, your personal finance assistant. I see you're a {user_type}. Let me help you with your financial goals. First, what is your approximate monthly income?"
        
        elif state == "ask_income":
            try:
                income = float(user_input)
                collected_data["income"] = income
                self.conversation_states[user_id]["state"] = "ask_expenses"
                return f"Great! Your monthly income is ${income:,.2f}. Now, what are your approximate monthly expenses? Please provide a total amount."
            except ValueError:
                return "I didn't understand that. Please enter a numerical value for your monthly income (e.g., 2000)."
        
        elif state == "ask_expenses":
            try:
                expenses = float(user_input)
                collected_data["expenses"] = expenses
                savings = collected_data["income"] - expenses
                savings_rate = (savings / collected_data["income"]) * 100 if collected_data["income"] > 0 else 0
                
                self.conversation_states[user_id]["state"] = "ask_goals"
                return f"Your monthly expenses are ${expenses:,.2f}. That means you're saving ${savings:,.2f} per month, which is a {savings_rate:.1f}% savings rate. What are your main financial goals? (e.g., saving for education, buying a house, retirement)"
            except ValueError:
                return "I didn't understand that. Please enter a numerical value for your monthly expenses (e.g., 1500)."
        
        elif state == "ask_goals":
            collected_data["goals"] = user_input
            self.conversation_states[user_id]["state"] = "ask_risk_tolerance"
            return f"Understood! Your goal is to {user_input}. Now, how would you describe your risk tolerance? (Conservative, Moderate, or Aggressive)"
        
        elif state == "ask_risk_tolerance":
            risk_tolerance = user_input.lower()
            if risk_tolerance not in ["conservative", "moderate", "aggressive"]:
                return "Please choose: Conservative, Moderate, or Aggressive."
            
            collected_data["risk_tolerance"] = risk_tolerance
            self.conversation_states[user_id]["state"] = "provide_advice"
            
            # Generate personalized advice based on collected data
            return self.generate_personalized_advice(collected_data, user_type)
        
        elif state == "provide_advice":
            # Reset conversation for new questions
            self.conversation_states[user_id]["state"] = "ready"
            return self.answer_general_question(user_input, user_type, collected_data)
        
        elif state == "ready":
            return self.answer_general_question(user_input, user_type, collected_data)
    
    def generate_personalized_advice(self, data, user_type):
        income = data.get("income", 0)
        expenses = data.get("expenses", 0)
        savings = income - expenses
        savings_rate = (savings / income) * 100 if income > 0 else 0
        goals = data.get("goals", "")
        risk_tolerance = data.get("risk_tolerance", "moderate")
        
        if user_type == "student":
            if savings_rate < 10:
                savings_advice = "Your savings rate is lower than recommended. Try to reduce discretionary spending on entertainment and eating out."
            elif savings_rate < 20:
                savings_advice = "Your savings rate is good for a student. Consider setting up automatic transfers to make saving effortless."
            else:
                savings_advice = "Excellent savings rate! You're building great financial habits early."
                
            investment_advice = "As a student, focus on building an emergency fund first. Then consider low-cost index funds for long-term growth."
            
        else:  # professional
            if savings_rate < 15:
                savings_advice = "Your savings rate could be improved. Consider reviewing your monthly subscriptions and discretionary spending."
            elif savings_rate < 25:
                savings_advice = "Your savings rate is solid. Make sure you're taking advantage of employer retirement matching if available."
            else:
                savings_advice = "Excellent savings rate! You're well on your way to financial independence."
                
            if risk_tolerance == "conservative":
                investment_advice = "With a conservative approach, consider high-yield savings accounts, CDs, and bond funds for stability."
            elif risk_tolerance == "moderate":
                investment_advice = "A balanced portfolio of index funds, some bonds, and maybe a few individual stocks could work well for you."
            else:  # aggressive
                investment_advice = "With your aggressive risk tolerance, you might consider growth stocks, sector ETFs, and possibly some alternative investments."
        
        return f"""Based on your information, here's my personalized advice:

1. **Savings**: {savings_advice}
2. **Investments**: {investment_advice}
3. **Goals**: For your goal of {goals}, I recommend setting aside ${savings * 0.3:,.2f}-${savings * 0.5:,.2f} monthly specifically for this purpose.

What specific financial questions would you like to explore further?"""
    
    def answer_general_question(self, user_input, user_type, collected_data=None):
        # This is a mock implementation - in a real scenario, you would call the IBM Granite API
        responses = {
            "student": {
                "savings": "As a student, consider setting up automatic transfers to a savings account. Even small amounts like $20 per week add up over time!",
                "taxes": "Did you know students may be eligible for education tax credits? Keep track of your tuition expenses for potential deductions.",
                "investments": "Starting early is key! Consider low-cost index funds or a robo-advisor with small, regular contributions.",
                "budget": "Try the 50/30/20 rule: 50% needs, 30% wants, 20% savings. Use budgeting apps to track your spending.",
                "default": "I'd recommend starting with a simple budget to track your income and expenses. This will help you identify areas where you can save more effectively."
            },
            "professional": {
                "savings": "Professionals should aim for 3-6 months of living expenses in an emergency fund. Consider high-yield savings accounts for better returns.",
                "taxes": "As a professional, look into retirement account contributions (401k, IRA) which can reduce your taxable income and grow tax-deferred.",
                "investments": "Diversify your portfolio across different asset classes. Consider speaking with a financial advisor about your long-term goals.",
                "budget": "Track your cash flow meticulously. Professionals often have more complex finances - consider using specialized software.",
                "default": "Based on your income level, I'd recommend maximizing your retirement contributions and considering additional investment vehicles like real estate or brokerage accounts."
            }
        }
        
        # Simple intent detection
        user_input_lower = user_input.lower()
        
        if "save" in user_input_lower or "emergency" in user_input_lower:
            topic = "savings"
        elif "tax" in user_input_lower or "deduct" in user_input_lower:
            topic = "taxes"
        elif "invest" in user_input_lower or "stock" in user_input_lower or "fund" in user_input_lower:
            topic = "investments"
        elif "budget" in user_input_lower or "spend" in user_input_lower:
            topic = "budget"
        else:
            topic = "default"
            
        # Add some variability to responses
        responses_list = [
            responses[user_type][topic],
            f"Great question about {topic}! {responses[user_type][topic]}",
            f"Based on your profile as a {user_type}, I'd recommend: {responses[user_type][topic]}"
        ]
        
        return random.choice(responses_list)
    
    def generate_budget_summary(self, income, expenses, user_type="student"):
        savings = income - sum(expenses.values())
        savings_percentage = (savings / income * 100) if income > 0 else 0
        
        if user_type == "student":
            advice = f"Your savings rate is {savings_percentage:.1f}%. For students, aiming for 10-15% is great! Consider finding ways to reduce discretionary spending if you want to save more."
        else:
            advice = f"Your savings rate is {savings_percentage:.1f}%. Professionals should target 15-20% for a healthy financial future. Look into optimizing your larger expenses like housing and transportation."
            
        return {
            "income": income,
            "expenses": expenses,
            "savings": savings,
            "savings_percentage": savings_percentage,
            "advice": advice
        }
    
    def get_spending_insights(self, expenses):
        total = sum(expenses.values())
        insights = []
        
        if expenses.get("Housing", 0) / total > 0.3:
            insights.append("Your housing costs are above the recommended 30% of expenses. Consider finding ways to reduce this if possible.")
        
        if expenses.get("Food", 0) / total > 0.15:
            insights.append("You're spending quite a bit on food. Meal prepping and limiting eating out could help save money.")
            
        if expenses.get("Entertainment", 0) / total > 0.1:
            insights.append("Your entertainment spending is high. Look for free or low-cost alternatives for fun activities.")
            
        if not insights:
            insights.append("Your spending distribution looks reasonable. Keep up the good financial habits!")
            
        return insights

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
    
if "user_type" not in st.session_state:
    st.session_state.user_type = "student"
    
if "budget_data" not in st.session_state:
    st.session_state.budget_data = None

if "granite_ai" not in st.session_state:
    st.session_state.granite_ai = IBMGraniteAI()

if "user_id" not in st.session_state:
    st.session_state.user_id = str(random.randint(1000, 9999))

# Sidebar
with st.sidebar:
    st.markdown('<div class="sidebar-title">💰 FinSmart AI</div>', unsafe_allow_html=True)
    
    st.markdown("### User Profile")
    user_type = st.radio(
        "I am a:",
        ["Student", "Professional"],
        key="user_type_selector",
        index=0 if st.session_state.user_type == "student" else 1
    )
    st.session_state.user_type = user_type.lower()
    
    st.markdown("---")
    st.markdown("### Budget Summary")
    
    if st.session_state.budget_data:
        st.metric("Monthly Income", f"${st.session_state.budget_data['income']:,.2f}")
        st.metric("Total Expenses", f"${sum(st.session_state.budget_data['expenses'].values()):,.2f}")
        st.metric("Monthly Savings", f"${st.session_state.budget_data['savings']:,.2f}")
        st.metric("Savings Rate", f"{st.session_state.budget_data['savings_percentage']:.1f}%")
        
        fig = go.Figure(data=[go.Pie(
            labels=list(st.session_state.budget_data['expenses'].keys()),
            values=list(st.session_state.budget_data['expenses'].values()),
            hole=0.4
        )])
        fig.update_layout(showlegend=True, height=200, margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig, use_container_width=True)
        
        st.info(st.session_state.budget_data['advice'])
    else:
        st.info("Complete the budget assessment to see your summary here.")
    
    st.markdown("---")
    st.markdown("### Quick Questions")
    
    quick_questions = [
        "How can I save more money?",
        "What are good investments for beginners?",
        "How to create a budget?",
        "What tax deductions can I claim?",
        "How to build credit?"
    ]
    
    for question in quick_questions:
        if st.button(question, key=f"qq_{question}"):
            timestamp = datetime.now().strftime("%H:%M:%S")
            st.session_state.messages.append({"role": "user", "content": question, "timestamp": timestamp})
            
            # Generate AI response
            ai_response = st.session_state.granite_ai.answer_general_question(
                question, st.session_state.user_type
            )
            timestamp = datetime.now().strftime("%H:%M:%S")
            st.session_state.messages.append({"role": "assistant", "content": ai_response, "timestamp": timestamp})
            
            st.rerun()
    
    st.markdown("---")
    st.markdown("### About")
    st.info("""
    FinSmart AI leverages IBM Granite models to provide personalized financial guidance for savings, taxes, and investments.
    """)

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown('<div class="main-header">FinSmart AI</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Your intelligent personal finance assistant powered by IBM Granite AI</div>', unsafe_allow_html=True)
    
    # Chat container
    st.markdown("### 💬 Chat with FinSmart")
    
    # Create a container for the chat messages
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    
    # Display welcome message if no messages yet
    if len(st.session_state.messages) == 0:
        welcome_msg = st.session_state.granite_ai.generate_response("", st.session_state.user_type, st.session_state.user_id)
        st.session_state.messages.append({"role": "assistant", "content": welcome_msg, "timestamp": datetime.now().strftime("%H:%M:%S")})
    
    # Display chat messages
    for message in st.session_state.messages:
        if message["role"] == "user":
            st.markdown(f'<div class="user-message">{message["content"]}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="message-timestamp" style="text-align: right;">{message["timestamp"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="bot-message">{message["content"]}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="message-timestamp">{message["timestamp"]}</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Input area
    user_input = st.text_input("Type your financial question or response here:", key="user_input", placeholder="E.g., My monthly income is $2000")
    
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        if st.button("Send Message"):
            if user_input:
                # Add user message to chat
                timestamp = datetime.now().strftime("%H:%M:%S")
                st.session_state.messages.append({"role": "user", "content": user_input, "timestamp": timestamp})
                
                # Generate AI response
                ai_response = st.session_state.granite_ai.generate_response(
                    user_input, st.session_state.user_type, st.session_state.user_id
                )
                timestamp = datetime.now().strftime("%H:%M:%S")
                st.session_state.messages.append({"role": "assistant", "content": ai_response, "timestamp": timestamp})
                
                # Rerun to update the chat
                st.rerun()
    
    with col2:
        if st.button("Clear Chat"):
            st.session_state.messages = []
            # Reset conversation state
            if "granite_ai" in st.session_state and hasattr(st.session_state.granite_ai, "conversation_states"):
                if st.session_state.user_id in st.session_state.granite_ai.conversation_states:
                    del st.session_state.granite_ai.conversation_states[st.session_state.user_id]
            st.rerun()

with col2:
    st.markdown("### 📊 Budget Assessment")
    
    with st.form("budget_form"):
        income = st.number_input("Monthly Income ($)", min_value=0, step=100, key="income")
        
        st.subheader("Monthly Expenses")
        housing = st.number_input("Housing ($)", min_value=0, step=100, key="housing")
        food = st.number_input("Food ($)", min_value=0, step=50, key="food")
        transportation = st.number_input("Transportation ($)", min_value=0, step=50, key="transportation")
        utilities = st.number_input("Utilities ($)", min_value=0, step=50, key="utilities")
        entertainment = st.number_input("Entertainment ($)", min_value=0, step=50, key="entertainment")
        other = st.number_input("Other Expenses ($)", min_value=0, step=50, key="other")
        
        submitted = st.form_submit_button("Generate Budget Summary")
        
        if submitted:
            expenses = {
                "Housing": housing,
                "Food": food,
                "Transportation": transportation,
                "Utilities": utilities,
                "Entertainment": entertainment,
                "Other": other
            }
            
            st.session_state.budget_data = st.session_state.granite_ai.generate_budget_summary(
                income, expenses, st.session_state.user_type
            )
            
            # Add spending insights to chat
            insights = st.session_state.granite_ai.get_spending_insights(expenses)
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            for insight in insights:
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": f"📊 Budget Insight: {insight}",
                    "timestamp": timestamp
                })
            
            st.rerun()
    
    st.markdown("---")
    st.markdown("### 💡 Financial Tips")
    
    if st.session_state.user_type == "student":
        tips = [
            "Use student discounts whenever possible - they can save you 10-20% on many purchases",
            "Consider a part-time job or freelance work to build your savings while studying",
            "Open a high-yield savings account to maximize your interest earnings",
            "Start building credit responsibly with a student credit card",
            "Take advantage of free financial literacy resources on campus"
        ]
    else:
        tips = [
            "Maximize your employer's 401(k) match - it's free money for your retirement",
            "Consider automating your investments with dollar-cost averaging",
            "Review your insurance policies annually to ensure adequate coverage",
            "Diversify your investment portfolio to manage risk effectively",
            "Create an emergency fund with 3-6 months of living expenses"
        ]
    
    for tip in tips:
        st.info(f"💡 {tip}")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; color: #6c757d;">
        <p>Powered by IBM Granite AI • Built for Financial Empowerment</p>
    </div>
    """,
    unsafe_allow_html=True
)