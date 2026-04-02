import asyncio
import aiohttp

#Стоимость валют
currency_base = [
    {'USD': ('RUB', 'EUR', 'KZT')}, 
    {'RUB': ('USD', 'EUR', 'KZT')},
    {'KZT': ('RUB', 'EUR', 'USD')}
]

async def get_current_currency(
        *, data: list[dict]
        ):
    result = []

    async with aiohttp.ClientSession() as session:
        for item in data:
            for base, quotes in item.items():
                for _quote in quotes:
                    async with session.get(f'https://api.frankfurter.dev/v2/rates?base={base}&quotes={_quote}') as response:
                        response_dict = (await response.json())
                        result.extend(response_dict)
                        #ready_currencies.append({'base': result['base'], 'quote': result['quote'], 'rate': result['rate']})
    print(f'Result of req to currency api:\n{result}')
    return result
        

# asyncio.run(get_current_currency(data=currency_base))


