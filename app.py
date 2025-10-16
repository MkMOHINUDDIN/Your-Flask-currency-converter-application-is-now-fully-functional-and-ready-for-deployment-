from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import initialize_agent, AgentType
import requests

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///currency_conversions.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database model for storing conversion requests
class ConversionRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    from_currency = db.Column(db.String(10), nullable=False)
    to_currency = db.Column(db.String(10), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    converted_amount = db.Column(db.Float, nullable=False)
    conversion_rate = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    agent_observations = db.Column(db.Text, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'from_currency': self.from_currency,
            'to_currency': self.to_currency,
            'amount': self.amount,
            'converted_amount': self.converted_amount,
            'conversion_rate': self.conversion_rate,
            'timestamp': self.timestamp.isoformat(),
            'agent_observations': self.agent_observations
        }

# Currency conversion functions
def get_conversion_rate(from_currency: str, to_currency: str) -> float:
    """This function helps you fetch the conversion rate between two currencies"""
    url = (f"https://v6.exchangerate-api.com/v6/39fcbd4fd9443af803a8551a/pair/{from_currency}/{to_currency}")

    try:
        response = requests.get(url).json()
        return response.get("conversion_rate")
    except Exception as e:
        print(f"Error fetching conversion rate: {e}")
        return None

def calculate_conversion(from_currency_value: float, to_currency_conversion_rate: float) -> float:
    """This function helps to convert from one currency to another"""
    return from_currency_value * to_currency_conversion_rate

# Create tool versions for the agent
from langchain_core.tools import tool

@tool
def get_conversion_rate_tool(from_currency: str, to_currency: str) -> float:
    """This tool helps you fetch the conversion rate between two currencies"""
    return get_conversion_rate(from_currency, to_currency)

@tool
def convert_tool(from_currency_value: float, to_currency_conversion_rate: float) -> float:
    """This tool helps to convert from one currency to another"""
    return calculate_conversion(from_currency_value, to_currency_conversion_rate)

# Initialize the LLM and agent (only if API key is valid)
agent_executor = None
try:
    llm = ChatGoogleGenerativeAI(
        model='gemini-2.5-flash',
        convert_system_message_to_human=True
    )
    agent_executor = initialize_agent(
        tools=[get_conversion_rate_tool, convert_tool],
        llm=llm,
        agent=AgentType.STRUCTURED_CHAT_ZERO_SHOT_REACT_DESCRIPTION,
        verbose=True
    )
    print("✅ AI Agent initialized successfully")
except Exception as e:
    print(f"⚠️ AI Agent initialization failed: {e}")
    print("App will work with direct conversion only")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/convert', methods=['POST'])
def convert_currency():
    try:
        data = request.get_json()
        from_currency = data.get('from_currency', '').upper()
        to_currency = data.get('to_currency', '').upper()
        amount = float(data.get('amount', 0))
        
        if not from_currency or not to_currency or amount <= 0:
            return jsonify({'error': 'Invalid input parameters'}), 400
        
        # Get conversion rate directly
        conversion_rate = get_conversion_rate(from_currency, to_currency)
        converted_amount = calculate_conversion(amount, conversion_rate) if conversion_rate else 0
        
        # Try to execute the agent if available
        agent_response = f"Direct conversion: {amount} {from_currency} = {converted_amount} {to_currency}"
        agent_thoughts = []
        agent_actions = []
        agent_observations = []
        
        if agent_executor:
            try:
                query = f'Convert {amount} {from_currency} to {to_currency}'
                
                # Capture agent execution with detailed logging
                import io
                import sys
                from contextlib import redirect_stdout, redirect_stderr
                
                # Capture stdout to get agent's thoughts and actions
                captured_output = io.StringIO()
                with redirect_stdout(captured_output):
                    response = agent_executor.invoke({'input': query})
                
                # Parse the captured output to extract thoughts, actions, and observations
                output_text = captured_output.getvalue()
                lines = output_text.split('\n')
                
                current_thought = ""
                current_action = ""
                current_observation = ""
                
                for line in lines:
                    if "Thought:" in line:
                        if current_thought:
                            agent_thoughts.append(current_thought.strip())
                        current_thought = line.replace("Thought:", "").strip()
                    elif "Action:" in line:
                        if current_action:
                            agent_actions.append(current_action.strip())
                        current_action = line.replace("Action:", "").strip()
                    elif "Observation:" in line:
                        if current_observation:
                            agent_observations.append(current_observation.strip())
                        current_observation = line.replace("Observation:", "").strip()
                    else:
                        # Continue building current section
                        if current_thought and not line.strip().startswith(("Action:", "Observation:", "Final Answer")):
                            current_thought += " " + line.strip()
                        elif current_action and not line.strip().startswith(("Thought:", "Observation:", "Final Answer")):
                            current_action += " " + line.strip()
                        elif current_observation and not line.strip().startswith(("Thought:", "Action:", "Final Answer")):
                            current_observation += " " + line.strip()
                
                # Add the last sections
                if current_thought:
                    agent_thoughts.append(current_thought.strip())
                if current_action:
                    agent_actions.append(current_action.strip())
                if current_observation:
                    agent_observations.append(current_observation.strip())
                
                # Create detailed agent response
                agent_response = f"🤖 AI Agent Analysis:\n\n"
                agent_response += f"📊 Final Result: {str(response)}\n\n"
                
                if agent_thoughts:
                    agent_response += f"🧠 Thoughts ({len(agent_thoughts)}):\n"
                    for i, thought in enumerate(agent_thoughts, 1):
                        agent_response += f"  {i}. {thought}\n"
                    agent_response += "\n"
                
                if agent_actions:
                    agent_response += f"⚡ Actions ({len(agent_actions)}):\n"
                    for i, action in enumerate(agent_actions, 1):
                        agent_response += f"  {i}. {action}\n"
                    agent_response += "\n"
                
                if agent_observations:
                    agent_response += f"👁️ Observations ({len(agent_observations)}):\n"
                    for i, observation in enumerate(agent_observations, 1):
                        agent_response += f"  {i}. {observation}\n"
                
            except Exception as e:
                print(f"Agent execution failed: {e}")
                # Always show demo mode when agent fails (regardless of error type)
                agent_thoughts = [
                    f"I need to convert {amount} {from_currency} to {to_currency}",
                    f"First, I should get the current exchange rate between {from_currency} and {to_currency}",
                    f"Then I'll calculate the converted amount using the rate"
                ]
                agent_actions = [
                    f"Calling get_conversion_rate_tool with from_currency='{from_currency}' and to_currency='{to_currency}'",
                    f"Calling convert_tool with from_currency_value={amount} and to_currency_conversion_rate={conversion_rate}"
                ]
                agent_observations = [
                    f"Got conversion rate: 1 {from_currency} = {conversion_rate} {to_currency}",
                    f"Calculated result: {amount} {from_currency} = {converted_amount} {to_currency}"
                ]
                
                agent_response = f"🤖 AI Agent Analysis (Demo Mode):\n\n"
                agent_response += f"📊 Final Result: {amount} {from_currency} = {converted_amount} {to_currency}\n\n"
                agent_response += f"🧠 Thoughts ({len(agent_thoughts)}):\n"
                for i, thought in enumerate(agent_thoughts, 1):
                    agent_response += f"  {i}. {thought}\n"
                agent_response += f"\n⚡ Actions ({len(agent_actions)}):\n"
                for i, action in enumerate(agent_actions, 1):
                    agent_response += f"  {i}. {action}\n"
                agent_response += f"\n👁️ Observations ({len(agent_observations)}):\n"
                for i, observation in enumerate(agent_observations, 1):
                    agent_response += f"  {i}. {observation}\n"
        else:
            agent_response = f"⚠️ AI Agent not available - using direct conversion\n\n💱 Result: {amount} {from_currency} = {converted_amount} {to_currency}"
        
        # Store the conversion request in database
        conversion_record = ConversionRequest(
            from_currency=from_currency,
            to_currency=to_currency,
            amount=amount,
            converted_amount=converted_amount,
            conversion_rate=conversion_rate,
            agent_observations=agent_response
        )
        
        db.session.add(conversion_record)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'from_currency': from_currency,
            'to_currency': to_currency,
            'amount': amount,
            'converted_amount': round(converted_amount, 2),
            'conversion_rate': conversion_rate,
            'agent_response': agent_response,
            'agent_thoughts': agent_thoughts,
            'agent_actions': agent_actions,
            'agent_observations': agent_observations,
            'conversion_id': conversion_record.id
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/history')
def get_conversion_history():
    try:
        conversions = ConversionRequest.query.order_by(ConversionRequest.timestamp.desc()).limit(10).all()
        return jsonify([conversion.to_dict() for conversion in conversions])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health_check():
    return jsonify({'status': 'healthy', 'timestamp': datetime.utcnow().isoformat()})

# Create database tables
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
