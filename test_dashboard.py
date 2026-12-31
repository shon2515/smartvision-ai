"""Run with python test_dashboard.py from the repository root."""
from streamlit.testing.v1 import AppTest

app = AppTest.from_file("app.py", default_timeout=20).run()
assert not app.exception and app.metric[0].value == "430"
app.selectbox[1].select("bus").run()
assert app.metric[0].value == "2"
app.selectbox[0].select("uav0000117_02622_v").run()
assert app.info and not app.exception
app.segmented_control[0].set_value("Track explorer").run()
assert app.metric[-1].value == "172"
for q in ["Show track 209", "longest", "99999", "average speed"]:
    app.text_input[0].set_value(q).run()
    assert not app.exception
    if q == "99999":
        assert app.info
    if q == "average speed":
        assert app.warning
app.segmented_control[0].set_value("Retrieval benchmark").run()
app.selectbox[0].select("negative").run()
assert not app.exception and app.dataframe
print("Dashboard checks passed")
