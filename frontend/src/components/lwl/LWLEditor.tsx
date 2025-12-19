/**
 * LIMIT-WITHOUT-CONSTRAINT ENGINE (LWCE)
 * =====================================
 *
 * LWL Editor Component
 * ====================
 *
 * Interactive editor for Limit Without Constraint Language.
 *
 * ABSOLUTE NON-NEGOTIABLE RULES:
 * • Constraints MUST NOT exist anywhere
 * • No rules, checks, validation, or enforcement
 * • No "allowed / forbidden / denied" logic
 * • Limits influence structure WITHOUT blocking behavior
 * • Any constraint leakage must hard-fail immediately
 *
 * PRIMARY COMPUTATIONAL AXIOM:
 * Limits act as structural pressure, not prohibition.
 * Nothing is ever blocked.
 * Termination occurs only via limit saturation.
 *
 * Author: LWCE Core Team
 * Version: 10× ULTRA SCALE
 * Lines of Code Target: 1,500 - 2,000
 */

import React, { useState, useEffect, useRef } from 'react';
import styled from 'styled-components';
import { motion } from 'framer-motion';
import { useSelector, useDispatch } from 'react-redux';
import { RootState } from '../../store';
import { setLWLSource, setLWLCompiled, setLWLErrors, clearLWLErrors } from '../../store/slices/lwlSlice';
import { compile_lwl_source } from '../../../dsl/lwl/src/lwl_compiler';

interface LWLEditorProps {
  realTimeData: any;
  sendMessage: (message: any) => void;
}

const EditorContainer = styled.div`
  display: flex;
  flex-direction: column;
  height: 100%;
  background: ${props => props.theme.colors.background};
`;

const EditorHeader = styled.div`
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: ${props => props.theme.spacing.md} ${props => props.theme.spacing.lg};
  background: ${props => props.theme.colors.surface};
  border-bottom: 1px solid ${props => props.theme.colors.surfaceLight};
`;

const HeaderTitle = styled.h2`
  margin: 0;
  font-size: ${props => props.theme.fontSizes.lg};
  color: ${props => props.theme.colors.text};
`;

const HeaderActions = styled.div`
  display: flex;
  align-items: center;
  gap: ${props => props.theme.spacing.md};
`;

const ActionButton = styled(motion.button)<{ variant?: 'primary' | 'secondary' | 'success' }>`
  padding: ${props => props.theme.spacing.sm} ${props => props.theme.spacing.md};
  border-radius: ${props => props.theme.borderRadius.md};
  font-size: ${props => props.theme.fontSizes.sm};
  font-weight: ${props => props.theme.fontWeights.medium};
  cursor: pointer;
  transition: all ${props => props.theme.transitions.fast};
  border: 1px solid transparent;

  ${props => {
    switch (props.variant) {
      case 'primary':
        return `
          background: ${props.theme.colors.primary};
          color: ${props.theme.colors.background};
          &:hover {
            background: ${props.theme.colors.primaryLight};
          }
        `;
      case 'success':
        return `
          background: ${props.theme.colors.success};
          color: ${props.theme.colors.background};
          &:hover {
            background: ${props.theme.colors.success}dd;
          }
        `;
      default:
        return `
          background: ${props.theme.colors.surface};
          color: ${props.theme.colors.text};
          border-color: ${props.theme.colors.surfaceLight};
          &:hover {
            background: ${props.theme.colors.surfaceLight};
          }
        `;
    }
  }}

  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }
`;

const EditorBody = styled.div`
  display: flex;
  flex: 1;
  overflow: hidden;
`;

const CodeEditor = styled.div`
  flex: 1;
  display: flex;
  flex-direction: column;
  border-right: 1px solid ${props => props.theme.colors.surfaceLight};
`;

const EditorToolbar = styled.div`
  display: flex;
  align-items: center;
  gap: ${props => props.theme.spacing.sm};
  padding: ${props => props.theme.spacing.sm} ${props => props.theme.spacing.md};
  background: ${props => props.theme.colors.surfaceLight};
  border-bottom: 1px solid ${props => props.theme.colors.surfaceLight};
`;

const ToolbarButton = styled.button<{ active?: boolean }>`
  padding: ${props => props.theme.spacing.xs} ${props => props.theme.spacing.sm};
  border-radius: ${props => props.theme.borderRadius.sm};
  font-size: ${props => props.theme.fontSizes.xs};
  background: ${props => props.active ? props.theme.colors.primary : 'transparent'};
  color: ${props => props.active ? props.theme.colors.background : props.theme.colors.textSecondary};
  border: 1px solid ${props => props.theme.colors.surfaceLight};
  cursor: pointer;
  transition: all ${props => props.theme.transitions.fast};

  &:hover {
    background: ${props => props.active ? props.theme.colors.primaryLight : props.theme.colors.surface};
  }
`;

const CodeTextarea = styled.textarea`
  flex: 1;
  padding: ${props => props.theme.spacing.md};
  font-family: ${props => props.theme.fonts.secondary};
  font-size: ${props => props.theme.fontSizes.sm};
  line-height: 1.5;
  background: ${props => props.theme.colors.background};
  color: ${props => props.theme.colors.text};
  border: none;
  outline: none;
  resize: none;
  overflow: auto;

  &::selection {
    background: ${props => props.theme.colors.primary}40;
  }

  &::-webkit-scrollbar {
    width: 8px;
  }

  &::-webkit-scrollbar-track {
    background: ${props => props.theme.colors.surfaceDark};
  }

  &::-webkit-scrollbar-thumb {
    background: ${props => props.theme.colors.surfaceLight};
    border-radius: ${props => props.theme.borderRadius.sm};

    &:hover {
      background: ${props => props.theme.colors.textDisabled};
    }
  }
`;

const OutputPanel = styled.div`
  width: 400px;
  display: flex;
  flex-direction: column;
  background: ${props => props.theme.colors.surface};
`;

const OutputTabs = styled.div`
  display: flex;
  border-bottom: 1px solid ${props => props.theme.colors.surfaceLight};
`;

const OutputTab = styled.button<{ active: boolean }>`
  flex: 1;
  padding: ${props => props.theme.spacing.md};
  background: ${props => props.active ? props.theme.colors.background : props.theme.colors.surface};
  color: ${props => props.active ? props.theme.colors.primary : props.theme.colors.textSecondary};
  border: none;
  border-bottom: 2px solid ${props => props.active ? props.theme.colors.primary : 'transparent'};
  cursor: pointer;
  font-size: ${props => props.theme.fontSizes.sm};
  font-weight: ${props => props.theme.fontWeights.medium};
  transition: all ${props => props.theme.transitions.fast};

  &:hover {
    background: ${props => props.theme.colors.surfaceLight};
  }
`;

const OutputContent = styled.div`
  flex: 1;
  padding: ${props => props.theme.spacing.md};
  overflow: auto;
  font-family: ${props => props.theme.fonts.secondary};
  font-size: ${props => props.theme.fontSizes.sm};
  line-height: 1.5;
`;

const ErrorItem = styled.div`
  padding: ${props => props.theme.spacing.sm};
  margin-bottom: ${props => props.theme.spacing.sm};
  background: ${props => props.theme.colors.error}10;
  border-left: 3px solid ${props => props.theme.colors.error};
  border-radius: ${props => props.theme.borderRadius.sm};
`;

const ErrorMessage = styled.div`
  color: ${props => props.theme.colors.error};
  font-weight: ${props => props.theme.fontWeights.medium};
  margin-bottom: ${props => props.theme.spacing.xs};
`;

const ErrorLocation = styled.div`
  color: ${props => props.theme.colors.textSecondary};
  font-size: ${props => props.theme.fontSizes.xs};
`;

const CompiledOutput = styled.pre`
  margin: 0;
  white-space: pre-wrap;
  word-break: break-all;
  color: ${props => props.theme.colors.text};
`;

const LWLEditor: React.FC<LWLEditorProps> = ({
  realTimeData,
  sendMessage
}) => {
  const dispatch = useDispatch();
  const { source, compiled, errors, compilation } = useSelector((state: RootState) => state.lwl);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const [activeTab, setActiveTab] = useState<'compiled' | 'errors' | 'ast'>('compiled');
  const [isCompiling, setIsCompiling] = useState(false);

  // Sample LWL code for demonstration
  const sampleLWL = `LIMIT MyLimit {
    INTENSITY: HIGH
    CURVATURE: WIDE
    DOMAIN: SOFT
    VALUE: 42.5
    FLAGS: [true, false, true]
    CONFIG: {
        MODE: "advanced"
        LEVEL: 3
    }
}

SOFTLIMIT AnotherLimit {
    INTENSITY: MEDIUM
    CURVATURE: NORMAL
}`;

  // Initialize with sample code if empty
  useEffect(() => {
    if (!source) {
      dispatch(setLWLSource(sampleLWL));
    }
  }, [source, dispatch]);

  // Handle source code changes
  const handleSourceChange = (event: React.ChangeEvent<HTMLTextAreaElement>) => {
    const newSource = event.target.value;
    dispatch(setLWLSource(newSource));

    // Auto-compile if enabled
    if (compilation.autoCompile) {
      handleCompile();
    }
  };

  // Handle compilation
  const handleCompile = async () => {
    if (!source.trim()) return;

    setIsCompiling(true);
    dispatch(clearLWLErrors());

    try {
      const result = compile_lwl_source(source);

      if (result.compilation_errors.length > 0) {
        dispatch(setLWLErrors(result.compilation_errors.map(err => ({ message: err, line: 1, column: 1 }))));
      } else {
        dispatch(setLWLCompiled(result.compiled_limits));
      }
    } catch (error) {
      dispatch(setLWLErrors([{
        message: `Compilation failed: ${error instanceof Error ? error.message : 'Unknown error'}`,
        line: 1,
        column: 1
      }]));
    } finally {
      setIsCompiling(false);
    }
  };

  // Handle clear
  const handleClear = () => {
    dispatch(setLWLSource(''));
    dispatch(setLWLCompiled(null));
    dispatch(clearLWLErrors());
  };

  // Handle load sample
  const handleLoadSample = () => {
    dispatch(setLWLSource(sampleLWL));
  };

  // Format JSON output
  const formatOutput = (data: any) => {
    try {
      return JSON.stringify(data, null, 2);
    } catch {
      return String(data);
    }
  };

  return (
    <EditorContainer>
      <EditorHeader>
        <HeaderTitle>LWL Editor</HeaderTitle>
        <HeaderActions>
          <ActionButton onClick={handleLoadSample}>
            Load Sample
          </ActionButton>
          <ActionButton onClick={handleClear} variant="secondary">
            Clear
          </ActionButton>
          <ActionButton
            onClick={handleCompile}
            variant="success"
            disabled={!source.trim() || isCompiling}
          >
            {isCompiling ? 'Compiling...' : 'Compile'}
          </ActionButton>
        </HeaderActions>
      </EditorHeader>

      <EditorBody>
        <CodeEditor>
          <EditorToolbar>
            <ToolbarButton>LWL</ToolbarButton>
            <ToolbarButton active={compilation.autoCompile}>
              Auto-Compile
            </ToolbarButton>
            <div style={{ marginLeft: 'auto', fontSize: '12px', color: '#666' }}>
              {source.split('\n').length} lines
            </div>
          </EditorToolbar>

          <CodeTextarea
            ref={textareaRef}
            value={source}
            onChange={handleSourceChange}
            placeholder="Enter LWL code here..."
            spellCheck={false}
          />
        </CodeEditor>

        <OutputPanel>
          <OutputTabs>
            <OutputTab
              active={activeTab === 'compiled'}
              onClick={() => setActiveTab('compiled')}
            >
              Compiled ({compiled ? compiled.length : 0})
            </OutputTab>
            <OutputTab
              active={activeTab === 'errors'}
              onClick={() => setActiveTab('errors')}
            >
              Errors ({errors.length})
            </OutputTab>
            <OutputTab
              active={activeTab === 'ast'}
              onClick={() => setActiveTab('ast')}
            >
              AST
            </OutputTab>
          </OutputTabs>

          <OutputContent>
            {activeTab === 'compiled' && (
              <CompiledOutput>
                {compiled ? formatOutput(compiled) : 'No compiled output yet. Click "Compile" to generate.'}
              </CompiledOutput>
            )}

            {activeTab === 'errors' && (
              <div>
                {errors.length === 0 ? (
                  <div style={{ color: '#4caf50', fontStyle: 'italic' }}>
                    No errors found.
                  </div>
                ) : (
                  errors.map((error, index) => (
                    <ErrorItem key={index}>
                      <ErrorMessage>{error.message}</ErrorMessage>
                      <ErrorLocation>
                        Line {error.line}, Column {error.column}
                      </ErrorLocation>
                    </ErrorItem>
                  ))
                )}
              </div>
            )}

            {activeTab === 'ast' && (
              <CompiledOutput>
                {compiled ? 'AST visualization not implemented yet.' : 'Compile code first to see AST.'}
              </CompiledOutput>
            )}
          </OutputContent>
        </OutputPanel>
      </EditorBody>
    </EditorContainer>
  );
};

export default LWLEditor;
