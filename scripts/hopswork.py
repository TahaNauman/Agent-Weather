import hopsworks
from common import key

project = hopsworks.login(api_key_value=key("HOPSWORKS_API_KEY"))
print("project:", project.name)
fs = project.get_feature_store()
print("feature store:", fs.name)