
if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer

if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@transformer
def transform(df, *args, **kwargs):
    assert df.isnull().sum().sum() == 0, "Dataset contains missing values"
    assert df['target'].nunique() == 3, "Expected exactly 3 classes"

    print("Dataset validation successful")
    print("Number of classes:", df['target'].nunique())

    return df


@test
def test_output(output, *args):
    assert output.isnull().sum().sum() == 0
    assert output['target'].nunique() == 3
