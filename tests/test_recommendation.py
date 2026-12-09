from recommendation import eligible,estimate,details

def model(): return {'id':'org/model','pricing':{'prompt':'0.000001','completion':'0.000002'},'context_length':4096,'top_provider':{'max_completion_tokens':1024},'supported_parameters':['tools']}
def test_cost(): assert estimate(model(),{'input_tokens':1000,'output_tokens':500})==.002
def test_constraints():
    assert eligible(model(),{'tools_only':True,'max_cost':.002})
    assert not eligible(model(),{'free_only':True})
    assert not eligible(model(),{'max_cost':.001})
    assert not eligible(model(),{'min_context':5000})
    assert not eligible(model(),{'output_tokens':2000})
def test_unknown():
    m=model();m['pricing']={};assert estimate(m,{}) is None;assert not eligible(m,{'free_only':True});assert details(m,{})['parameters'] is None
