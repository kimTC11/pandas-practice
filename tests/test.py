from faker import Faker
from faker.providers import internet

fake = Faker()
fake = Faker('vi_VN')
print(fake.name())


print("---------------")
print(fake.country())


print("----------")
print(fake.company())


print("----------")
fake.add_provider(internet)


print(fake.date_time_this_decade())