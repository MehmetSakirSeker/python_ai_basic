import difflib
import json
from openai import OpenAI

client = OpenAI(api_key="API_KEY")

def database_reader():
    with open('db.json', 'r', encoding='utf-8') as file:
        return json.load(file)

def database_writer(data):
    with open('db.json', 'w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

def find_close_matches(question, questions):
    matches = difflib.get_close_matches(question, questions, n=1, cutoff=0.6)
    return matches[0] if matches else None

def find_answer(question, database):
    for answer in database["questions"]:
        if answer["question"].lower() == question.lower():
            return answer["answer"]
    return None

def gpt_fallback(question):
    #GPT'den cevap alma
    try:
        response = client.responses.create(
            model="gpt-4o-mini",
            input=f"Answer this question briefly: {question}"
        )
        return response.output_text.strip()
    except Exception as e:
        return f"GPT error: {e}"

def chatbot():
    db = database_reader()

    while True:
        promt = input("You: ")
        if promt.lower() == "exit":
            break

        question = find_close_matches(promt, [q["question"] for q in db["questions"]])

        if question:
            gived_answer = find_answer(question, db)
            print(f"Bot: \"{gived_answer}\"")
        else:
            # GPT'den cevap alma
            gpt_answer = gpt_fallback(promt)
            print(f"Bot (GPT): \"{gpt_answer}\"")

            # Kullanıcıya eklemek isteyip istemediğini sor
            choice = input("Do you want me to remember this answer? (yes/no): ").lower()
            if choice == "yes":
                db["questions"].append({"question": promt, "answer": gpt_answer})
                database_writer(db)
                print("Bot: Saved to database.")

if __name__ == '__main__':
    chatbot()
