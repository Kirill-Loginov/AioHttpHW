from json import dumps
from aiohttp import web
from sqlalchemy.ext.asyncio import AsyncSession
from db import close_orm, create_orm
from sqlalchemy.exc import IntegrityError
from db import Session, User, Advertisement


async def orm_context(app: web.Application):
    print("START")
    await create_orm()
    yield
    await close_orm()
    print("FINISH")


@web.middleware
async def session_middleware(request: web.Request, handler):
    async with Session() as session:
        request.session = session
        response = await handler(request)
        return response


app = web.Application()
app.cleanup_ctx.append(orm_context)
app.middlewares.append(session_middleware)


def get_http_error(error_cls, error_message: dict | list | str):
    error_message = dumps({"error": error_message})
    error = error_cls(text=error_message, content_type="application/json")
    return error


async def add_user(session: AsyncSession, user: User):
    session.add(user)
    try:
        await session.commit()
    except IntegrityError:
        raise get_http_error(web.HTTPConflict, "user already exists")

async def add_advertisement(session: AsyncSession, advertisement: Advertisement):
    session.add(advertisement)
    try:
        await session.commit()
    except IntegrityError:
        raise get_http_error(web.HTTPConflict, "advertisement already exists")


class UserView(web.View):

    @property
    def user_id(self) -> int:
        return int(self.request.match_info["user_id"])

    @property
    def session(self) -> AsyncSession:
        return self.request.session

    async def get_user(self) -> User:
        user = await self.session.get(User, self.user_id)
        if user is None:
            raise get_http_error(web.HTTPNotFound, "user not found")
        return user

    async def get(self):
        user = await self.get_user()
        return web.json_response(user.dict)

    async def post(self):
        json_data = await self.request.json()
        user = User(name=json_data["name"], password=json_data["password"])
        await add_user(self.session, user)
        return web.json_response(user.id_dict)

    async def patch(self):
        json_data = await self.request.json()
        user = await self.get_user()
        if "name" in json_data:
            user.name = json_data["name"]
        if "password" in json_data:
            user.password = json_data["password"]
        await add_user(self.session, user)
        return web.json_response(user.id_dict)

    async def delete(self):
        user = await self.get_user()
        await self.session.delete(user)
        await self.session.commit()
        return web.json_response({"status": "deleted"})


class AdvertisementView(web.View):

    @property
    def advertisement_id(self) -> int:
        return int(self.request.match_info["advertisement_id"])

    @property
    def session(self) -> AsyncSession:
        return self.request.session

    async def get_advertisement(self) -> Advertisement:
        advertisement = await self.session.get(Advertisement, self.advertisement_id)
        if advertisement is None:
            raise get_http_error(web.HTTPNotFound, "advertisement not found")
        return advertisement

    async def get(self):
        advertisement = await self.get_advertisement()
        return web.json_response(advertisement.dict)

    async def post(self):
        json_data = await self.request.json()
        advertisement = Advertisement(title=json_data["title"], description=json_data["description"], user_id=json_data["user_id"])
        await add_advertisement(self.session, advertisement)
        return web.json_response(advertisement.id_dict)

    async def patch(self):
        json_data = await self.request.json()
        advertisement = await self.get_advertisement()
        if "title" in json_data:
            advertisement.title = json_data["title"]
        if "description" in json_data:
            advertisement.description = json_data["description"]
        if "user_id" in json_data:
            advertisement.user_id = json_data["user_id"]
        await add_advertisement(self.session, advertisement)
        return web.json_response(advertisement.id_dict)

    async def delete(self):
        advertisement = await self.get_advertisement()
        await self.session.delete(advertisement)
        await self.session.commit()
        return web.json_response({"status": "deleted"})


app.add_routes(
    [
        web.post("/users", UserView),
        web.get(r"/users/{user_id:\d+}", UserView),
        web.patch(r"/users/{user_id:\d+}", UserView),
        web.delete(r"/users/{user_id:\d+}", UserView),
        web.post("/advertisements", AdvertisementView),
        web.get(r"/advertisements/{advertisement_id:\d+}", AdvertisementView),
        web.patch(r"/advertisements/{advertisement_id:\d+}", AdvertisementView),
        web.delete(r"/advertisements/{advertisement_id:\d+}", AdvertisementView),
    ]
)

web.run_app(app)
