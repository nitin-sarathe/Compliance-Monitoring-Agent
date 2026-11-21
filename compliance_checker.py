
def check_compliance(document_text):

    text = document_text.lower()

    compliance_rules = {
        "GST Registration": [
            "gst registration",
            "gstin",
            "goods and services tax"
        ],

        "PAN Details": [
            "permanent account number",
            "pan number",
            "pan card"
        ],

        "Company Registration": [
            "certificate of incorporation",
            "company registration",
            "cin number"
        ],

        "Employee Records": [
            "employee records",
            "employee details",
            "payroll"
        ],

        "Annual Filing": [
            "annual return",
            "annual filing",
            "financial statements"
        ]
    }

    results = []

    for rule, keywords in compliance_rules.items():

        found = any(
            keyword in text for keyword in keywords
        )

        if found:
            status = "Mention Found"
        else:
            status = "Not Found - Review Required"

        results.append({
            "Requirement": rule,
            "Status": status
        })

    return results
