// Long disjoint passages, one called in reverse.
// Cut at the blank or after the short call. Both runs use ordinary calls.
Count reversed_words[2][N][N]{};
Best reversed_example[2][N];
template<int n> void intervals(const Call *w, int calls) {
    constexpr int gap=(n==839), length=n-(1-gap);
    constexpr int lower=gap?413:406, slack=length-2*lower;
    const Call *a=w+(1-gap);
    Call b[length];
    reverse_copy(a,a+length,b);
    int record=lower-1;
    // Compare a[i..i+k) to b[j..j+k). Nonoverlap means i+j+2k<=length.
    // Both i and j are at most slack. At fixed delta=j-i, each such
    // comparison must include the same 32-letter window of a.
    static_assert(slack>=0 && slack+32<=lower);
    for (int delta=-slack;delta<=slack;++delta) {
        if (memcmp(a+slack,b+slack+delta,32)) continue;
        for (int i=max(0,-delta);2*i+delta+2*record+2<=length;++i) {
            int j=i+delta;
            int k=record+1;
            if (memcmp(a+i,b+j,k)) continue;
            while (i+j+2*k+2<=length && a[i+k]==b[j+k]) ++k;
            record=k;
        }
    }
    if (record>=lower) {
        reversed_words[gap][record][calls]+=copies;
        reversed_example[gap][calls].add(N-record,w,n);
    }
}

void interval_report() {
    for (int g=0;g<=1;++g) {
        int n=g?839:834;
        for (int k=1;k<=n/2;++k) for (int b=0;b<n;++b)
            if (reversed_words[g][k][b]) cout<<"interval "<<n<<" "<<k<<" "<<b<<" "
                                            <<reversed_words[g][k][b]<<"\n";
        for (int b=0;b<n;++b) {
            auto &r=reversed_example[g][b];
            if (r.distance<N) cout<<"reverse "<<n<<" "<<N-r.distance<<" "<<b<<" "<<r.text<<"\n";
        }
    }
}
// All cyclic reflections and the reflection fixing the cut at a short
// group or gap. Input w[0..n) is followed by a blank iff n is odd.
template<int n> void reflection(const Call *w, int calls) {
    constexpr int gap=n%2, m=n+gap;
    constexpr int full=m/64, tail=m%64;
    static_assert(m==840 || m==834);
    using U = uint64_t;
    alignas(64) U bits[2*m], target[full+1]{};
    alignas(64) U diff[m];
    Call forward[2*m], reversed[m];
    for (int i=0;i<n;++i) forward[i]=reversed[m-1-i]=w[i];
    if constexpr (gap) forward[n]=reversed[0]=0;
    memcpy(forward+m,forward,m);
    U x=0;
    for (int j=m+62; j>=0; --j) {
        x=(x<<1)|forward[j];
        if (j<m) bits[j]=x;
    }
    memcpy(bits+m,bits,m*sizeof(U));
    for (int j=0;j<m;++j) target[j/64]|=U(reversed[j])<<(j%64);
    constexpr U mask=(U(1)<<tail)-1;
    for(int k=0;k<m;++k)
        diff[k]=popcount((bits[64*full+k]^target[full])&mask);
    for (int j=0;j<full;++j)
        for(int k=0;k<m;++k)
            diff[k]+=popcount(bits[64*j+k]^target[j]);
    // The blank at m-1 is opposite k. If w[k] is a bob, it was
    // counted twice in diff[k], once for each end of the pair.
    U least=m;
    for (int k=0;k<m;++k)
        least=min(least,diff[k]/2-gap*forward[k]);
    const int axis=gap?m-1:0;
    int fixed=diff[axis]/2;
    for (int j=0;j<2;++j) {
        int d=j?fixed:int(least);
        distances[gap][j][d]+=copies;
        best[gap][j][calls].add(d,w,n);
    }
    // Longest ordinary palindromic substring, wholly inside the cut.
    // A palindrome longer by at least two contains one longer by two.
    for (int parity=0;parity<2;++parity) {
        auto &out=section[gap][parity];
        int width=out.distance==N?parity:N-out.distance+2;
        int first=1-gap;
        int longest=-1;
        while(width<=n-first) {
            int j=first;
            for (;j+width<=n;++j)
                if (memcmp(w+j,reversed+(m-j-width),width)==0) break;
            if (j+width>n) break;
            longest=width;
            width+=2;
        }
        if (longest>=0) out.add(N-longest,w,n);
    }
}
