from asyncio import run
from aiohttp import ClientSession

async def main():
    async with ClientSession() as session:
############################################################################## ЗАПРОСЫ ПОЛЬЗОВАТЕЛИ
        # async with session.post('http://127.0.0.1:8080/users',
        #     json={"name": "user_3", "password": "9090"},
        #     ) as response:
        #     print(response.status)
        #     print(await response.json())

        # async with session.get('http://127.0.0.1:8080/users/3') as response:
        #     print(response.status)
        #     print(await response.json())

        # async with session.patch('http://127.0.0.1:8080/users/4',
        #     json={"name": "new_name_2"}) as response:
        #     print(response.status)
        #     print(await response.json())

        # async with session.delete("http://127.0.0.1:8080/users/3") as response:
        #     print(response.status)
        #     print(await response.json())
############################################################################## ЗАПРОСЫ ОБЪЯВЛЕНИЯ
        # async with session.post('http://127.0.0.1:8080/advertisements',
        #     json={"title": "title_3", "description": "blabla3", "user_id": 3},
        #     ) as response:
        #     print(response.status)
        #     print(await response.json())

        async with session.get('http://127.0.0.1:8080/advertisements/3') as response:
            print(response.status)
            print(await response.json())

        # async with session.patch('http://127.0.0.1:8080/advertisements/4',
        #     json={"title": "new_title_3"}) as response:
        #     print(response.status)
        #     print(await response.json())

        # async with session.delete("http://127.0.0.1:8080/advertisements/4") as response:
        #     print(response.status)
        #     print(await response.json())

run(main())
