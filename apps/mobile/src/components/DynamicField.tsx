import React from 'react';
import { Pressable, StyleSheet, Text, TextInput, View } from 'react-native';

import { TemplateField } from '../types/api';

interface Props {
  field: TemplateField;
  value: any;
  onChange: (value: any, isNonconformity?: boolean) => void;
}

const parseOptions = (options: any): Array<{ value: string; label: string }> => {
  if (!options) {
    return [];
  }

  if (Array.isArray(options)) {
    if (options.length > 0 && typeof options[0] === 'string') {
      return options.map((v) => ({ value: String(v), label: String(v) }));
    }
    return options.map((v) => ({ value: String(v.value), label: String(v.label ?? v.value) }));
  }

  return [];
};

export const DynamicField: React.FC<Props> = ({ field, value, onChange }) => {
  const options = parseOptions(field.options_json);

  if (field.field_type === 'select') {
    return (
      <View style={styles.block}>
        <Text style={styles.label}>{field.label}</Text>
        <View style={styles.rowWrap}>
          {options.map((option) => (
            <Pressable
              key={option.value}
              style={[styles.choice, value === option.value && styles.choiceActive]}
              onPress={() => onChange(option.value, option.value === 'NC')}
            >
              <Text style={[styles.choiceText, value === option.value && styles.choiceTextActive]}>{option.label}</Text>
            </Pressable>
          ))}
        </View>
      </View>
    );
  }

  if (field.field_type === 'checklist') {
    const current: Record<string, 'C' | 'NC'> = value ?? {};
    return (
      <View style={styles.block}>
        <Text style={styles.label}>{field.label}</Text>
        {options.map((option) => {
          const itemStatus = current[option.value];
          return (
            <View key={option.value} style={styles.checklistRow}>
              <Text style={styles.checklistItem}>{option.label}</Text>
              <View style={styles.rowWrap}>
                <Pressable
                  style={[styles.choice, itemStatus === 'C' && styles.choiceActive]}
                  onPress={() => onChange({ ...current, [option.value]: 'C' }, false)}
                >
                  <Text style={[styles.choiceText, itemStatus === 'C' && styles.choiceTextActive]}>C</Text>
                </Pressable>
                <Pressable
                  style={[styles.choice, itemStatus === 'NC' && styles.choiceActiveDanger]}
                  onPress={() => onChange({ ...current, [option.value]: 'NC' }, true)}
                >
                  <Text style={[styles.choiceText, itemStatus === 'NC' && styles.choiceTextActive]}>NC</Text>
                </Pressable>
              </View>
            </View>
          );
        })}
      </View>
    );
  }

  if (field.field_type === 'boolean') {
    return (
      <View style={styles.block}>
        <Text style={styles.label}>{field.label}</Text>
        <View style={styles.rowWrap}>
          <Pressable style={[styles.choice, value === true && styles.choiceActive]} onPress={() => onChange(true)}>
            <Text style={[styles.choiceText, value === true && styles.choiceTextActive]}>Sim</Text>
          </Pressable>
          <Pressable
            style={[styles.choice, value === false && styles.choiceActiveDanger]}
            onPress={() => onChange(false, true)}
          >
            <Text style={[styles.choiceText, value === false && styles.choiceTextActive]}>Não</Text>
          </Pressable>
        </View>
      </View>
    );
  }

  const keyboardType = field.field_type === 'number' ? 'numeric' : 'default';
  const multiline = field.field_type === 'textarea';

  return (
    <View style={styles.block}>
      <Text style={styles.label}>{field.label}</Text>
      <TextInput
        style={[styles.input, multiline && styles.textarea]}
        multiline={multiline}
        keyboardType={keyboardType as any}
        value={value == null ? '' : String(value)}
        onChangeText={(text) => {
          if (field.field_type === 'number') {
            const parsed = text === '' ? null : Number(text);
            onChange(Number.isNaN(parsed) ? null : parsed);
            return;
          }
          onChange(text);
        }}
        placeholder={field.field_type === 'date' ? 'AAAA-MM-DD' : field.field_type === 'time' ? 'HH:mm' : ''}
      />
    </View>
  );
};

const styles = StyleSheet.create({
  block: {
    marginBottom: 14,
  },
  label: {
    fontWeight: '600',
    marginBottom: 6,
    color: '#17324f',
  },
  input: {
    borderWidth: 1,
    borderColor: '#b9c7d5',
    borderRadius: 10,
    paddingHorizontal: 12,
    paddingVertical: 10,
    backgroundColor: '#fff',
  },
  textarea: {
    minHeight: 90,
    textAlignVertical: 'top',
  },
  rowWrap: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  choice: {
    borderWidth: 1,
    borderColor: '#91a9bd',
    borderRadius: 20,
    paddingVertical: 6,
    paddingHorizontal: 12,
    backgroundColor: '#fff',
  },
  choiceActive: {
    borderColor: '#17616f',
    backgroundColor: '#e0f4f7',
  },
  choiceActiveDanger: {
    borderColor: '#a22323',
    backgroundColor: '#fde8e8',
  },
  choiceText: {
    color: '#344b61',
    fontWeight: '500',
  },
  choiceTextActive: {
    color: '#0f2338',
  },
  checklistRow: {
    marginBottom: 8,
  },
  checklistItem: {
    marginBottom: 4,
    color: '#243a52',
  },
});
