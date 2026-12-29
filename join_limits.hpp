// Included inside row_partitions.cpp only when compiled with -DENUMERATE_JOINS.
// Before an original call there is one other possible call. Follow it into
// an old group of six. It arrives h rows into that group, h in {0,2,4}.
// In particular this table does not assume a length or a list of omissions.
struct JoinCount {
    int least=5040, most=0;
    long long successful=0, orbits=0, cuts=0;
    void add(const JoinCount& x, int weight) {
        least=min(least,x.least);
        most=max(most,x.most);
        successful+=x.successful*weight;
        orbits+=x.orbits*weight;
        cuts+=x.cuts*weight;
    }
    void output(int stabilizer) const {
        assert(successful*stabilizer%20==0 && orbits%20==0 && cuts%20==0);
        cout<<' '<<least<<' '<<most<<' '<<successful*stabilizer/20<<' '
            <<orbits/20<<' '<<cuts/20;
    }
};

// Global totals weighted to account for changes of names.
// A marked successful cut fixes a row, hence all the bell names.
struct BySize {
    long long count=0,optimal=0;
    int fewest=840, most=0;
    void record(int bobs, int weight) {
        count+=weight;
        most=max(most,bobs);
        if (bobs<fewest) {
            optimal=0;
            fewest=bobs;
        }
        if (bobs==fewest) optimal+=weight;
    }
};
BySize size_data[840];
map<int,long long> by_loss;

struct JoinTables {
    // Every vertex names one of the original groups of six.
    // next[i][c] is the next group under OLD call c. Only the first
    // 60 vertices have a choice of old calling.
    int next[840][2], fixed[840], target[2][840][2];
    int succ[840], pred[840], letter[840], rev_letter[840];
    int position[840], side[840], enter[840], offset[840];
    int lengths[2];
    int weight, bobs, best, copies;

    void read(int w) {
        weight=w;
        for (int i=0;i<840;++i) {
            cin>>next[i][0]>>next[i][1]>>fixed[i];
            assert(cin && (fixed[i]==-1)==(i<60));
            for (int c:{0,1})
                assert((0<=next[i][c] && next[i][c]<840)==(i<60 || c==fixed[i]));
        }
        for (auto& table:target) for (auto& vertex:table)
            for (int& t:vertex) {
                cin>>t;
                assert(cin && 0<=t && t<2520);
            }
    }

    static int letters(const int* go,const int* call,int x,int k) {
        int s=0;
        while (k-- > 0) {
            s=2*s+call[x];
            x=go[x];
        }
        return s;
    }

    void direction(int rev) {
        const int *go=rev?pred:succ, *back=rev?succ:pred;
        const int *call=rev?rev_letter:letter;
        // Look up all the other calls.
        for (int i=0;i<840;++i) {
            int t=target[rev][i][1-call[i]];
            enter[i]=t/3;
            offset[i]=2*(t%3);
        }
        for (int i=0;i<840;++i) {
            // Go from the end of A, i, into the start of an ordinary
            // group z in B. Seek a second crossing from j in B to
            // group t in A. Read in the direction in which a possible
            // short group is entered part way through an old six.
            int z=enter[i], a=side[i];
            if (offset[i] || side[z]==a) continue;
            int m=lengths[a], n=lengths[1-a], j=back[z];
            for (int y=0;y<n && 6*y<=max(38,best);++y,j=back[j]) {
                int t=enter[j];
                if (side[t]!=a) continue;
                int x=(rev ? position[i]-position[t] : position[t]-position[i])-1;
                if (x<0) x+=m;
                int lost=6*(x+y)+offset[j];
                best=min(best,lost);
                if (lost!=38) continue;
                assert(x==4 && y==2 && offset[j]==2);
                // Check independently that only the PBBPB and BPP
                // case occurs. The replacements are B and P.
                assert(letters(go,call,i,5)==0b01101 && letters(go,call,j,3)==0b100);
                ++copies;
                size_data[m].record(bobs-3,weight);
            }
        }
    }

    void scan(int calls,int fixes,int first,JoinCount& item) {
        best=5040;
        copies=bobs=0;
        for (int i=0;i<840;++i) {
            int c=i<60?((calls>>(i/3))&1):fixed[i];
            bobs+=c;
            int j=next[i][c];
            letter[i]=rev_letter[j]=c;
            succ[i]=j;
            pred[j]=i;
            side[i]=-1;
        }
        int k=0;
        for (int i=0;i<840;++i) if (side[i]<0) {
            assert(k<2);
            int loc=0, j=i;
            do {
                assert(side[j]<0);
                side[j]=k;
                position[j]=loc++;
                j=succ[j];
            } while (j!=i);
            lengths[k++]=loc;
        }
        assert(k==2 && lengths[0]==first && min(first,840-first)>=30);
        for (int rev:{0,1}) direction(rev);
        assert(best>=38 && (best==38)==(copies!=0));
        item.least=min(item.least,best);
        item.most=max(item.most,best);
        item.successful+=copies>0;
        item.orbits+=(copies>0)*fixes;
        item.cuts+=copies;
        by_loss[best]+=weight*fixes;
        assert(best<178);
    }
    static void report() {
        for (auto [l,w]:by_loss) {
            assert(w%20==0);
            cout<<"loss "<<l<<' '<<w/20<<'\n';
        }
        for (int i=0;i<840;++i) {
            auto v=size_data[i];
            if (v.count) {
                assert(v.count%20==0 && v.optimal%20==0);
                cout<<"size "<<6*i<<' '<<v.count/20<<' '<<v.fewest
                    <<' '<<v.most<<' '<<v.optimal/20<<'\n';
            }
        }
    }
} join_tables;
