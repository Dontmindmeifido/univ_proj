#pragma once
#include <vector>
#include "meta.h"

class Validator {
public:
    template <typename T> bool verify_types(Meta& meta, T& cell_enumable);
    template <typename T> bool verify_types(T& type_able_1, T& type_able_2);
    template <typename T> bool verify_column_size(Meta& meta, T& cell_enumable);
};

template <typename T> 
bool Validator::verify_types(Meta& meta, T& cell_enumable) {
    if (meta.data_types[0] == "ANY") {
        return true;
    }

    for (int i = 1; i < (int)cell_enumable.get_cells().size(); i++) {
        if (meta.data_types[i] != cell_enumable.get_cells()[i].get_type_name()) {
            return false;
        }
    }

    return true;
}

template <typename T>
bool Validator::verify_types(T& type_able_1, T& type_able_2) {
    if (type_able_1.get_type_name() != type_able_2.get_type_name()) {
        return false;
    }

    return true;
}

template <typename T>
bool Validator::verify_column_size(Meta& meta, T& cell_enumable) {
    if (meta.column_size != cell_enumable.get_cells().size()) 
    return false;

    return true;
}