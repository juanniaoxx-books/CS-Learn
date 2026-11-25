#include <iostream>

class Sales_data {
    // friend declarations for nonmember Sales_data operations added
    friend Sales_data add(const Sales_data&, const Sales_data&);
    friend std::istream &read(std::istream&, Sales_data&);
    friend std::ostream &print(std::ostream&, const Sales_data&);
    public:
    // 构造函数
        Sales_data() = default;
        Sales_data(const std::string &s) : bookNo(s) { }
        Sales_data(const std::string &s, unsigned n, double p) 
                    : bookNo(s), units_sold(n), revenue(p * n) { }
        Sales_data(std::istream &);
        // 成员函数 member functions
        std::string isbn() const { return bookNo;} // return this->bookNo
        Sales_data& combine(const Sales_data&);
    private:
        double avg_price() const {return units_sold ? revenue/units_sold : 0; }
        std::string bookNo;
        unsigned int units_sold = 0;
        double revenue = 0.0;
};

Sales_data add(const Sales_data&, const Sales_data&);
std::istream &read(std::istream&, Sales_data&);
std::ostream &print(std::ostream&, const Sales_data&);