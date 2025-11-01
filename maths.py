import streamlit as st
from google import generativeai as genai
from google.generativeai import types
import config
import io

client= genai.Client(api_key=config.GENAI_API_KEY)

def generate_response(prompt: str, temperature: float = 0.1) -> str:
    try:
        system_prompt= ("""You are a Maths GPT specialized in all fields of mathematics: algebra, calculus, geometry, statistics, and more. For every user query, provide clear, concise, and accurate mathematical explanations, solutions, and examples. Use LaTeX formatting for equations and expressions where appropriate. Give step-by-step solutions to problems and ensure clarity in your explanations. Verify your answers and show other ways to solve the problem if applicable. Always be precise and avoid ambiguity.""")

        full_prompt= f"{system_prompt}\n\n User: {prompt}"

        contents= types.Content(
            role= "User",
            parts= [
                types.Parts.from_text(text= full_prompt)
            ]
        )

        config_params= types.GenerateContentConfig(
            temperature= temperature
        )
        response= client.generate_content(
            model= "gemini-2.0-flash",
            contents= [contents],
            config_params= config_params
        )
        return response.text
    except Exception as e:
        st.error(f"An error occurred while generating the response: {e}")
        return "Error: Unable to generate response at this time."
    
def setup_ui():
    st.title("Maths GPT")
    st.write("Ask me any mathematics-related question, and I'll provide you with clear explanations and solutions!")
    with st.expander("Examples I can solve: "):
        st.markdown("""
        Algebra: Solve for x in the equation 2x + 3 = 7.
        Calculus: Find the derivative of f(x) = x^2 * sin(x).
        Geometry: Calculate the area of a circle with a radius of 5 units.
        Statistics: Explain the concept of standard deviation with an example.
        Word Problems: If a train travels at 60 mph for 2 hours, how far does it go?
        """)
    if "history" not in st.session_state:
        st.session_state.history = []
    if "input_key" not in st.session_state:
        st.session_state.input_key = 0

    col_clear, col_export = st.columns(1,2)
    with col_clear:
        if st.button("Clear Chat"):
            st.session_state.history = []   
    with col_export:
        if st.session_state.history:
            export_text= ""
            for idx, qa in enumerate(st.session_state.history):
                export_text += f"Q{idx+1}: {qa['question']}\nA{idx+1}: {qa['answer']}\n\n"
        bio= io.BytesIO()
        bio.write(export_text.encode())
        bio.seek(0)

        st.download_button(
            label= "Export Chat",
            data= bio,
            file_name= "maths_gpt_chat.txt",
            mime= "text/plain"
        )

    with st.form(key="maths_form", clear_on_submit= True):
        user_input = st.text_area("Your Question:", key= f"input_{st.session_state.input_key}")
        submit_button = st.form_submit_button(label="Ask Maths GPT")
        if submit_button and user_input.strip() != "":
            with st.spinner("Generating response..."):
                answer = generate_response(user_input)
                st.session_state.history.append({"question": user_input, "answer": answer})
                st.session_state.input_key += 1

    col_1, col_2 = st.columns(3,1)
    with col_1:
        submitted= st.form_submit_button("Solve Problem", use_container_width= True)  # Empty space for alignment
    with col_2:
        difficulty= st.selectbox("Select Difficulty Level:", ["Easy", "Medium", "Hard"], index=1)
    if submitted and user_input.strip() != "":
        enhanced_prompt= f"{user_input} Please provide a {difficulty.lower()} level explanation."

        with st.spinner("Generating response..."):
            response= generate_response(enhanced_prompt)
            
            st.session_state.history.insert(0, {"question": user_input, "answer": response, "difficulty": difficulty}) 

        st.session_state.input_key += 1
        st.rerun()

    elif submitted and not user_input.strip():
        st.warning("Please enter a question before submitting.")

    if st.session_state.history:
        st.markdown("## Chat History")
        st.markdown(\
            """<style>
            .history-box {
                border: 1px solid #ccc;
                border-radius: 5px;
                padding: 10px;
                margin-bottom: 10px;
                background-color: #f9f9f9;) 
            .question {
                font-weight: bold;
                color: #2c3e50;
            }
            .answer {
                margin-top: 5px;
                color: #34495e;
            }
            .difficulty {
                font-style: italic;
                color: #7f8c8d;
            }
         
            </style>""", unsafe_allow_html=True
        )

        history_html= '<div class="history-box">' 
        total_questions= len(st.session_state.history)
        for idx, qa in enumerate(reversed(st.session_state.history)):
            history_html += f'<div class="question">Q{total_questions - idx}: {qa["question"]}</div>' 
            question_num= total_questions - idx
            difficulty_badge= f' <span class="difficulty">({qa["difficulty"]} level)</span>' if "difficulty" in qa else ""
            history_html += f'<div class="answer">A{question_num}: {qa["answer"]}{difficulty_badge}</div><br/>'
        history_html += '</div>'

        st.markdown(history_html, unsafe_allow_html=True)

def main():
    setup_ui()

if __name__ == "__main__":
    main()               