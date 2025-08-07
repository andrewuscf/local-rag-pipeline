import requests
from bs4 import BeautifulSoup
from langchain.chat_models import ChatOpenAI
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate

def fetch_form_html(url: str) -> str:
    resp = requests.get(url)
    resp.raise_for_status()
    return resp.text

def parse_form(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    form = soup.find("form")
    if not form:
        raise ValueError("No <form> tag found on the page")

    fields = []
    for inp in form.find_all(["input", "select", "textarea"]):
        field = {
            "tag": inp.name,
            "name": inp.get("name"),
            "type": inp.get("type"),
            "label": None
        }
        # Attempt to find associated label
        if inp.get("id"):
            label = soup.find("label", {"for": inp["id"]})
            if label:
                field["label"] = label.get_text(strip=True)
        fields.append(field)

    return {
        "action": form.get("action"),
        "method": form.get("method", "get").lower(),
        "fields": fields
    }

def interpret_form_schema(form_meta: dict) -> str:
    prompt = PromptTemplate.from_template("""
You are an expert at mapping raw web form data into a clean JSON schema.
Here is a form description:
{form_meta}

Provide a JSON schema with:
- Form action
- Method
- Structured fields with name, type, label (if you can infer a better label, include it)
""")
    chain = LLMChain(llm=ChatOpenAI(temperature=0), prompt=prompt)
    return chain.run(form_meta=form_meta)

if __name__ == "__main__":
    url = "https://bizfileonline.sos.ca.gov/search/business"
    html = fetch_form_html(url)
    form_meta = parse_form(html)
    schema_json = interpret_form_schema(form_meta)
    print("Generated JSON Schema:")
    print(schema_json)
