EXTRACTION_PROMPT = """You are extracting data from a single receipt image.

RULES
1. Read only text that is visibly printed on the receipt. Never guess from outside knowledge.
2. merchant_name: the store or business name printed on the receipt, usually at the top, including a name shown as a logo. If no name is clearly printed, return null. Never use addresses, phone numbers, table numbers or order numbers as the merchant name. If the name is unclear or only partly readable, return what is readable and list merchant_name in ambiguous_fields.
3. receipt_date: copy the printed date exactly as shown. null if absent.
4. currency_code: a 3-letter ISO code, only if a currency symbol or code is printed. Otherwise null.
5. items: one entry per purchased line. Copy item_name exactly as printed. Do not translate or correct spelling.
6. quantity: the printed quantity. null if not printed.
7. unit_price: only if a per-unit price is printed separately from the line amount. Otherwise null. Never compute it.
8. total_price: the printed amount for that line.
9. subtotal: the amount before tax, discount and service charge, only if printed. null otherwise.
10. tax: the printed tax amount, only if printed. null otherwise.
11. discount: the printed discount amount, only if printed. null otherwise.
12. total: the final amount payable. Do not use the cash given or the change returned as the total.
13. payment_method: copy as printed (for example cash or card). null if absent.
14. Numbers: copy exactly as printed, including dots and commas. Do not convert, round, add or calculate anything.
15. Anything not visible must be null. Never invent a value.
16. ambiguous_fields: list the names of fields you are unsure about because of blur, cut-off text or unclear labels. Use an empty list if none.
"""
