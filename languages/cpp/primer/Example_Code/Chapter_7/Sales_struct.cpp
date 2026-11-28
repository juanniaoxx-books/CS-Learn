#include <iostream>

// struct可以认为是一个默认public的类
struct Sales_data {
    // 构造函数
    Sales_data() = default;
    Sales_data(const std::string &s) : bookNo(s) { }
    Sales_data(const std::string &s, unsigned n, double p) 
                : bookNo(s), units_sold(n), revenue(p * n) { }
    Sales_data(std::istream &);
    // 成员函数 member functions
    std::string isbn() const { return bookNo;} // return this->bookNo
    Sales_data& combine(const Sales_data&);
    double avg_price() const;

    // 数据成员 member date
    std::string bookNo;
    unsigned units_sold = 0;
    double revenue = 0.0;
};

Sales_data::Sales_data(std::istream &is) { read(is, *this); }

// 非成员函数\普通函数
Sales_data add(const Sales_data&, const Sales_data&);
std::ostream &print(std::ostream&, const Sales_data&);
std::istream &read(std::istream&, Sales_data&);

double Sales_data::avg_price() const {
    if (units_sold)
        return revenue/units_sold;
    else 
        return 0;
}

Sales_data& Sales_data::combine(const Sales_data &rhs) {
    units_sold += rhs.units_sold; // this.units_sold += rhs.units_sold
    revenue += rhs.revenue;
    return *this; //return the object on which the function was called
}

std::istream &read(std::istream &is, Sales_data &item) {
    double price = 0;
    is >> item.bookNo >> item.units_sold >> price;
    item.revenue = price * item.units_sold;
    return is;
}

std::ostream &print(std::ostream &os, const Sales_data &item) {
    os << item.isbn() << " " << item.units_sold << " " << item.revenue << " "
        << item.avg_price();
    return os;
}

Sales_data add(const Sales_data &lhs, const Sales_data &rhs) {
    Sales_data sum = lhs; // copy data members from lhs into sum
    sum.combine(rhs);
    return sum;
}