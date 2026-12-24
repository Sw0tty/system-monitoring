import { inject, Injectable, signal } from "@angular/core";
import { FormControl, NonNullableFormBuilder, Validators } from "@angular/forms";
import { NzModalService } from "ng-zorro-antd/modal";
import { Observable, take } from "rxjs";
import { FlowNodeModalComponent } from "./flow-node-modal.component";
import { UniversalFormModalComponent } from "../../../universal-form-modal/universal-form-modal.component";
import { Flow, FlowNode } from "../../../../types/flow.type";


@Injectable({ providedIn: 'root' })
export class FlowNodeModalService {
    private readonly modal = inject(NzModalService);
    private readonly fb = inject(NonNullableFormBuilder);

    openEditModal(node: any, requiredData?: any): Observable<any | undefined> {
        const dynamicControls: Record<string, FormControl> = {};

        for (const [key, value] of Object.entries(node.data ?? {})) {
            if (key !== 'function') {
                dynamicControls[key] = this.fb.control(value, [Validators.required]);
            }
        }

        if (node.type === 'condition' || node.type === 'linear') {
            dynamicControls['function'] = this.fb.control(null, [Validators.required]);
        }

        const form = this.fb.group({
            id: [null, []],
            parent_id: [null, []],
            name: [null, [Validators.required]],
            type: [null, [Validators.required]],
            position: [null, []],
            size: [null, []],
            data: this.fb.group({
                ...dynamicControls,
            }),
        });

        if (node) {
            form.patchValue(node);
        }

        const isModalReady = signal<boolean>(false);
        const modalRef = this.modal.create({
            nzTitle: 'Редактирование',
            nzContent: UniversalFormModalComponent,
            nzFooter: null,
            nzWrapClassName: node.type !== 'container' ? 'wide-modal' : '',
            nzCentered: true,
            nzData: {
                form,
                component: FlowNodeModalComponent,
                isModalReady
            }
        });

        modalRef.afterOpen.pipe(take(1)).subscribe(() => {
            isModalReady.set(true);
        });

        return modalRef.afterClose;
    }
}
