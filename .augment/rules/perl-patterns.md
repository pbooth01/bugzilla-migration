# Common Perl to Python Patterns

## Bugzilla-Specific Patterns

### Bugzilla Object Creation
**Perl**:
```perl
my $bug = Bugzilla::Bug->new($bug_id);
my $user = Bugzilla->user;
```

**Python**:
```python
bug = await bug_service.get_bug(bug_id)
user = await get_current_user(token)  # FastAPI dependency
```

### Database Queries
**Perl**:
```perl
my $dbh = Bugzilla->dbh;
my $sth = $dbh->prepare("SELECT * FROM bugs WHERE bug_id = ?");
$sth->execute($bug_id);
my $row = $sth->fetchrow_hashref();
```

**Python** (with SQLAlchemy):
```python
async with get_db() as session:
    result = await session.execute(
        select(Bug).where(Bug.id == bug_id)
    )
    bug = result.scalar_one_or_none()
```

### Parameter Validation
**Perl**:
```perl
ThrowUserError('invalid_bug_id') unless $bug_id =~ /^\d+$/;
```

**Python** (Pydantic):
```python
class BugRequest(BaseModel):
    bug_id: int = Field(..., gt=0, description="Bug ID")
    
    @field_validator('bug_id')
    def validate_bug_id(cls, v):
        if v <= 0:
            raise ValueError('Invalid bug ID')
        return v
```

### Error Handling
**Perl**:
```perl
ThrowUserError('bug_access_denied', { bug_id => $bug_id });
ThrowCodeError('invalid_parameter', { param => 'bug_id' });
```

**Python**:
```python
from fastapi import HTTPException, status

raise HTTPException(
    status_code=status.HTTP_403_FORBIDDEN,
    detail=f"Access denied to bug {bug_id}"
)

raise HTTPException(
    status_code=status.HTTP_400_BAD_REQUEST,
    detail="Invalid parameter: bug_id"
)
```

## Common Perl Idioms

### Hash/Dictionary Operations
**Perl**:
```perl
my %params = @_;
my $value = $params{key} || 'default';
exists $params{key};
delete $params{key};
keys %params;
values %params;
```

**Python**:
```python
params = dict(kwargs)
value = params.get('key', 'default')
'key' in params
del params['key']
params.keys()
params.values()
```

### Array/List Operations
**Perl**:
```perl
my @items = (1, 2, 3);
push @items, 4;
my $item = pop @items;
my $first = shift @items;
unshift @items, 0;
my $length = scalar @items;
```

**Python**:
```python
items = [1, 2, 3]
items.append(4)
item = items.pop()
first = items.pop(0)
items.insert(0, 0)
length = len(items)
```

### String Manipulation
**Perl**:
```perl
my $str = "hello";
$str =~ s/hello/world/g;
$str =~ tr/a-z/A-Z/;
my @parts = split(/,/, $str);
my $joined = join(',', @parts);
$str =~ /pattern/ and do_something();
```

**Python**:
```python
import re

str_val = "hello"
str_val = re.sub(r'hello', 'world', str_val)
str_val = str_val.upper()
parts = str_val.split(',')
joined = ','.join(parts)
if re.search(r'pattern', str_val):
    do_something()
```

### Regular Expressions
**Perl**:
```perl
if ($str =~ /^(\d+)\.(\d+)$/) {
    my ($major, $minor) = ($1, $2);
}

$str =~ s/(\w+)@(\w+)/$2\@$1/;
```

**Python**:
```python
import re

match = re.match(r'^(\d+)\.(\d+)$', str_val)
if match:
    major, minor = match.groups()

str_val = re.sub(r'(\w+)@(\w+)', r'\2@\1', str_val)
```

### File I/O
**Perl**:
```perl
open(my $fh, '<', $filename) or die "Cannot open: $!";
while (my $line = <$fh>) {
    chomp $line;
    process($line);
}
close($fh);
```

**Python**:
```python
with open(filename, 'r') as fh:
    for line in fh:
        line = line.rstrip('\n')
        process(line)
```

### Object-Oriented Code
**Perl**:
```perl
package MyClass;
use base qw(ParentClass);

sub new {
    my $class = shift;
    my $self = $class->SUPER::new(@_);
    $self->{attribute} = 'value';
    return $self;
}

sub method {
    my ($self, $param) = @_;
    return $self->{attribute};
}
```

**Python**:
```python
class MyClass(ParentClass):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.attribute = 'value'
    
    def method(self, param: str) -> str:
        return self.attribute
```

### Subroutines/Functions
**Perl**:
```perl
sub my_function {
    my ($param1, $param2) = @_;
    return $param1 + $param2;
}

my $result = my_function(1, 2);
```

**Python**:
```python
def my_function(param1: int, param2: int) -> int:
    return param1 + param2

result = my_function(1, 2)
```

### List Comprehensions/Map/Grep
**Perl**:
```perl
my @doubled = map { $_ * 2 } @numbers;
my @evens = grep { $_ % 2 == 0 } @numbers;
```

**Python**:
```python
doubled = [x * 2 for x in numbers]
evens = [x for x in numbers if x % 2 == 0]
```

### Ternary Operator
**Perl**:
```perl
my $result = $condition ? 'yes' : 'no';
```

**Python**:
```python
result = 'yes' if condition else 'no'
```

### Undefined/None Checks
**Perl**:
```perl
if (defined $var) { }
my $value = $var // 'default';  # defined-or
```

**Python**:
```python
if var is not None:
    pass
value = var if var is not None else 'default'
```

