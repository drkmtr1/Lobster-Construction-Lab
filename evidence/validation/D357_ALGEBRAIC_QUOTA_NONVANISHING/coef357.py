"""Characteristic-two restricted determinant coefficient on finite row terms."""

def parity_coefficient(terms, quotas, meter):
    """Return exact parity and peak number of simultaneously live state keys.

    Each row is a sequence of distinct (difference column, actual host index)
    terms. Terms in the same column with different hosts are all retained.
    """
    length=len(terms)
    hosts=len(quotas)
    meter("events",48+12*hosts+18*length)
    if length>6 or hosts>6 or any(type(x) is not int or x<0 for x in quotas) or sum(quotas)!=length:
        raise ValueError("D357_MALFORMED_COEFFICIENT")
    for row in terms:
        meter("events",10+27*len(row))
        if (any(type(pair) not in (tuple,list) or len(pair)!=2 or
                type(pair[0]) is not int or type(pair[1]) is not int or
                not 0<=pair[0]<length or not 0<=pair[1]<hosts for pair in row)
                or len(set(map(tuple,row)))!=len(row)):
            raise ValueError("D357_MALFORMED_COEFFICIENT")
    current={(0,(0,)*hosts):None}
    peak=1
    for row in terms:
        meter("events",12)
        following={}
        for mask,receipts in current:
            meter("events",12)
            for col,host in row:
                meter("events",24)
                meter("attempts",1)
                bit=1<<col
                if mask&bit or receipts[host]==quotas[host]:
                    continue
                meter("events",36+6*hosts)
                vector=receipts[:host]+(receipts[host]+1,)+receipts[host+1:]
                key=(mask|bit,vector)
                if key in following:
                    del following[key]
                else:
                    if len(following)+len(current)>=4096:
                        raise ArithmeticError("D357_STATE_CAP_INVARIANT")
                    following[key]=None
                    peak=max(peak,len(following)+len(current))
        current=following
    meter("events",20+3*hosts)
    return int(((1<<length)-1,tuple(quotas)) in current),peak

def build_terms(rows,differences,hosts,meter):
    meter("events",25+18*len(differences)+12*len(rows))
    columns={weight:i for i,weight in enumerate(differences)}
    terms=[]
    for x in rows:
        row=[]
        for host,label in enumerate(hosts):
            meter("events",18)
            value=columns.get(abs(x-label))
            if value is not None:
                row.append((value,host))
        terms.append(row)
    return terms
