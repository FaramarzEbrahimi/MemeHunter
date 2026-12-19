from pythonforandroid.recipe import PythonRecipe


class CharsetNormalizerRecipe(PythonRecipe):
    version = '2.1.1'
    url = 'https://files.pythonhosted.org/packages/source/c/charset-normalizer/charset_normalizer-{version}.tar.gz'
    depends = ['python3']
    call_hostpython_via_targetpython = False


recipe = CharsetNormalizerRecipe()
